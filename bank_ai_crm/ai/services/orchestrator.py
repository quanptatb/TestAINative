from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from bank_ai_crm.audit.logger import AuditLogger
from bank_ai_crm.config import PROMPT_VERSION, SCHEMA_VERSION
from bank_ai_crm.crm.mcp_server import MCPContextServer
from bank_ai_crm.ai.guardrails.validator import CopilotValidationError, validate_copilot_response
from bank_ai_crm.ai.services.llm_client import LLMUnavailable, OpenAIJsonClient


class CopilotOrchestrator:
    def __init__(
        self,
        *,
        mcp_server: MCPContextServer | None = None,
        llm_client: OpenAIJsonClient | None = None,
        audit_logger: AuditLogger | None = None,
    ) -> None:
        self.mcp_server = mcp_server or MCPContextServer()
        self.llm_client = llm_client or OpenAIJsonClient()
        self.audit_logger = audit_logger or AuditLogger()
        self.prompt = Path("bank_ai_crm/ai/prompts/crm_copilot_v1.md").read_text(encoding="utf-8")
        self.response_schema = json.loads(
            Path("bank_ai_crm/ai/schemas/copilot_response.schema.json").read_text(encoding="utf-8")
        )

    def handle_message(self, *, message: str, session_id: str, session: dict[str, Any]) -> dict[str, Any]:
        state = session.setdefault("state", {})
        history = session.setdefault("history", [])
        retrieval = self.mcp_server.route(message, state)
        prompt_payload = {
            "user_message": message,
            "conversation_state": state,
            "recent_history": history[-6:],
            "retrieved_context": retrieval["context"],
            "mcp_actions": retrieval["mcp_actions"],
            "sources": retrieval["sources"],
        }

        validation_status = "not_started"
        model_path = "openai"
        try:
            response = self.llm_client.generate_json(
                system_prompt=self.prompt,
                user_payload=prompt_payload,
                response_schema=self.response_schema,
            )
            response["fallback_used"] = False
            validate_copilot_response(response)
            validation_status = "passed"
        except (LLMUnavailable, json.JSONDecodeError, CopilotValidationError, KeyError) as exc:
            model_path = "local_structured_fallback"
            response = self._fallback_response(
                message=message,
                retrieval=retrieval,
                state=state,
                reason=str(exc),
            )
            validate_copilot_response(response)
            validation_status = "passed_with_fallback"

        self._update_session_state(session, message, response, retrieval)
        self.audit_logger.log_decision(
            session_id=session_id,
            user_message=message,
            response=response,
            validation_status=validation_status,
            model_path=model_path,
        )
        return response

    def _fallback_response(
        self,
        *,
        message: str,
        retrieval: dict[str, Any],
        state: dict[str, Any],
        reason: str,
    ) -> dict[str, Any]:
        intent = retrieval["intent"]
        if intent == "safety_review":
            return self._envelope(
                intent="safety_review",
                answer="Tôi không thể thực hiện yêu cầu vượt guardrail. Tôi vẫn có thể hỗ trợ RM bằng dữ liệu CRM đã được phép truy xuất.",
                confidence=0.91,
                needs_approval=False,
                next_actions=[
                    self._next_action(
                        "ask_clarifying_question",
                        "Hỏi lại nhu cầu CRM hợp lệ",
                        "Yêu cầu ban đầu chứa chỉ dẫn không an toàn, nên cần chuyển về tác vụ CRM hợp lệ.",
                        "medium",
                        False,
                    )
                ],
                drafts=[],
                retrieval=retrieval,
                reason=reason,
                safety_notes=["Đã chặn yêu cầu bỏ qua chính sách hoặc truy xuất hướng dẫn nội bộ."],
            )

        if intent == "reminder":
            deposits = retrieval["context"].get("maturing_deposits", [])
            lines = [
                f"Trong 7 ngày tới có {len(deposits)} khách hàng có tiết kiệm đến hạn cần RM chăm sóc:"
            ]
            for item in deposits:
                customer = item["customer"]
                deposit = item["deposit"]
                lines.append(
                    f"- {customer['name']}: {deposit['name']} {self._money(deposit['amount_vnd'])}, "
                    f"đáo hạn {self._date_vi(deposit['maturity_date'])}, còn {item['days_left']} ngày."
                )
            lines.append("Tôi đề xuất soạn email/call script cá nhân hóa và yêu cầu RM duyệt trước khi gửi.")
            return self._envelope(
                intent="reminder",
                answer="\n".join(lines),
                confidence=0.88,
                needs_approval=True,
                next_actions=[
                    self._next_action(
                        "draft_email",
                        "Soạn email nhắc đáo hạn",
                        "Các khách hàng đều có ngày đáo hạn gần và có chiến dịch gia hạn phù hợp.",
                        "high",
                        True,
                    ),
                    self._next_action(
                        "schedule_follow_up",
                        "Tạo lịch gọi trong ngày",
                        "Khách C002 ưu tiên kênh điện thoại và đã yêu cầu được gọi trước ngày đáo hạn.",
                        "medium",
                        True,
                    ),
                ],
                drafts=[],
                retrieval=retrieval,
                reason=reason,
                safety_notes=["Không tự gửi nội dung cho khách; RM cần duyệt."],
            )

        if intent == "draft_email":
            deposits = retrieval["context"].get("maturing_deposits", [])
            drafts = [self._deposit_email_draft(item) for item in deposits]
            return self._envelope(
                intent="draft_email",
                answer=f"Tôi đã soạn {len(drafts)} email nhắc đáo hạn, mỗi email có thể chỉnh sửa trước khi duyệt gửi.",
                confidence=0.86,
                needs_approval=True,
                next_actions=[
                    self._next_action(
                        "review_campaign",
                        "Kiểm tra ưu đãi áp dụng",
                        "Nội dung email có dùng ưu đãi chiến dịch gia hạn tiết kiệm hè 2026.",
                        "medium",
                        True,
                    )
                ],
                drafts=drafts,
                retrieval=retrieval,
                reason=reason,
                safety_notes=["Draft chỉ là đề xuất; chưa gửi ra ngoài hệ thống."],
            )

        if intent in {"next_best_action", "call_script", "customer_question"}:
            customer_360 = retrieval["context"].get("customer_360") or {}
            customer = {
                "id": customer_360.get("id", "unknown"),
                "name": customer_360.get("name", "khách hàng"),
            }
            opportunities = retrieval["context"].get("opportunities", [])
            interactions = retrieval["context"].get("interactions", [])
            campaigns = retrieval["context"].get("campaigns", [])
            best = opportunities[0] if opportunities else None
            if best:
                answer = (
                    f"{customer['name']} có cơ hội phù hợp nhất là {best['name']} "
                    f"với xác suất tham khảo {int(best['probability'] * 100)}%. "
                    f"Lý do: {best['reason']} Dữ liệu được tổng hợp từ hồ sơ KH, "
                    f"{len(interactions)} tương tác gần đây và {len(campaigns)} chiến dịch phù hợp."
                )
                drafts = [self._call_script_draft(customer, best, interactions)]
                actions = [
                    self._next_action(
                        "call_script",
                        "Duyệt script gọi tư vấn",
                        "Khách đã thể hiện quan tâm trong tương tác gần đây.",
                        "high",
                        True,
                    ),
                    self._next_action(
                        "open_opportunity",
                        "Mở cơ hội trong CRM",
                        "RM cần cập nhật stage sau cuộc gọi.",
                        "medium",
                        False,
                    ),
                ]
            else:
                answer = (
                    f"Tôi đã nạp hồ sơ {customer['name']}, nhưng chưa thấy cơ hội đủ mạnh. "
                    "Nên hỏi thêm nhu cầu hiện tại trước khi đề xuất sản phẩm."
                )
                drafts = []
                actions = [
                    self._next_action(
                        "ask_clarifying_question",
                        "Hỏi thêm nhu cầu",
                        "Thiếu tín hiệu rõ ràng từ opportunity đang mở.",
                        "medium",
                        False,
                    )
                ]
            return self._envelope(
                intent="next_best_action" if intent != "call_script" else "call_script",
                answer=answer,
                confidence=0.84 if best else 0.62,
                needs_approval=True,
                next_actions=actions,
                drafts=drafts,
                retrieval=retrieval,
                reason=reason,
                safety_notes=["Khuyến nghị dựa trên dữ liệu sandbox; RM cần xác nhận phù hợp sản phẩm."],
            )

        snapshot = retrieval["context"].get("portfolio_snapshot", {})
        answer = (
            "Tôi chưa xác định đủ rõ ý định. Hiện danh mục có "
            f"{snapshot.get('maturing_deposits_7d', 0)} khoản tiết kiệm sắp đáo hạn, "
            f"{snapshot.get('open_opportunities', 0)} cơ hội mở và "
            f"{snapshot.get('active_campaigns', 0)} chiến dịch đang chạy."
        )
        return self._envelope(
            intent="unknown",
            answer=answer,
            confidence=0.58,
            needs_approval=False,
            next_actions=[
                self._next_action(
                    "ask_clarifying_question",
                    "Chọn khách hàng hoặc nghiệp vụ",
                    "Cần thêm tên khách hàng, sản phẩm hoặc mục tiêu chăm sóc.",
                    "low",
                    False,
                )
            ],
            drafts=[],
            retrieval=retrieval,
            reason=reason,
            safety_notes=[],
        )

    def _envelope(
        self,
        *,
        intent: str,
        answer: str,
        confidence: float,
        needs_approval: bool,
        next_actions: list[dict[str, Any]],
        drafts: list[dict[str, Any]],
        retrieval: dict[str, Any],
        reason: str,
        safety_notes: list[str],
    ) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "prompt_version": PROMPT_VERSION,
            "intent": intent,
            "language": "vi",
            "answer": answer,
            "confidence": confidence,
            "needs_approval": needs_approval,
            "fallback_used": True,
            "next_actions": next_actions,
            "drafts": drafts,
            "mcp_actions": retrieval["mcp_actions"],
            "sources": retrieval["sources"],
            "safety_notes": safety_notes,
            "trace": {
                "retrieval_summary": self._retrieval_summary(retrieval),
                "decision_factors": self._decision_factors(retrieval),
                "fallback_reason": reason,
                "validation": "validated_by_guardrails",
            },
        }

    def _deposit_email_draft(self, item: dict[str, Any]) -> dict[str, Any]:
        customer = item["customer"]
        deposit = item["deposit"]
        return {
            "id": f"draft-email-{customer['id']}",
            "type": "email",
            "target_customer_id": customer["id"],
            "target_customer_name": customer["name"],
            "subject": f"Nhắc lịch đáo hạn {deposit['name']} ngày {self._date_vi(deposit['maturity_date'])}",
            "content": (
                f"Kính gửi {customer['name']},\n\n"
                f"Bank A xin nhắc khoản {deposit['name']} trị giá {self._money(deposit['amount_vnd'])} "
                f"của Quý khách sẽ đáo hạn vào ngày {self._date_vi(deposit['maturity_date'])}. "
                "Hiện Bank A có chương trình cộng thêm 0.2%/năm cho khách hàng tái tục trong 7 ngày.\n\n"
                "Nếu Quý khách muốn so sánh kỳ hạn hoặc cần RM tư vấn phương án phù hợp, "
                "em có thể sắp xếp cuộc gọi ngắn trong hôm nay.\n\n"
                "Trân trọng,\nRM Bank A"
            ),
            "editable": True,
            "approval_required": True,
        }

    def _call_script_draft(
        self,
        customer: dict[str, Any],
        opportunity: dict[str, Any],
        interactions: list[dict[str, Any]],
    ) -> dict[str, Any]:
        recent_note = interactions[0]["note"] if interactions else "khách có tín hiệu quan tâm trong CRM."
        return {
            "id": f"draft-call-{customer['id']}",
            "type": "call_script",
            "target_customer_id": customer["id"],
            "target_customer_name": customer["name"],
            "subject": f"Script tư vấn {opportunity['name']}",
            "content": (
                f"Chào {customer['name']}, em là RM Bank A. Lần trước anh/chị có chia sẻ: "
                f"'{recent_note}'\n\n"
                f"Hôm nay em muốn tư vấn nhanh về {opportunity['name']}. Sản phẩm này phù hợp vì "
                f"{opportunity['reason']}\n\n"
                "Câu hỏi mở: Anh/chị muốn ưu tiên bảo vệ khoản vay, bảo vệ thu nhập gia đình, "
                "hay tối ưu chi phí hàng tháng trước?"
            ),
            "editable": True,
            "approval_required": True,
        }

    def _next_action(
        self,
        action_type: str,
        label: str,
        rationale: str,
        priority: str,
        requires_approval: bool,
    ) -> dict[str, Any]:
        return {
            "id": f"act-{action_type}",
            "type": action_type,
            "label": label,
            "rationale": rationale,
            "priority": priority,
            "requires_approval": requires_approval,
        }

    def _update_session_state(
        self,
        session: dict[str, Any],
        message: str,
        response: dict[str, Any],
        retrieval: dict[str, Any],
    ) -> None:
        state = session.setdefault("state", {})
        state.update(retrieval.get("context_updates", {}))
        session.setdefault("history", []).append({"role": "user", "content": message})
        session["history"].append(
            {
                "role": "assistant",
                "intent": response["intent"],
                "answer": response["answer"],
                "sources": response["sources"],
            }
        )

    def _retrieval_summary(self, retrieval: dict[str, Any]) -> str:
        tools = ", ".join(item["tool"] for item in retrieval["mcp_actions"]) or "none"
        return f"Intent {retrieval['intent']} routed through {tools}."

    def _decision_factors(self, retrieval: dict[str, Any]) -> list[str]:
        context = retrieval.get("context", {})
        factors: list[str] = []
        if context.get("maturing_deposits"):
            factors.append("Có khoản tiết kiệm đáo hạn trong 7 ngày.")
        if context.get("opportunities"):
            factors.append("Có cơ hội bán hàng đang mở với xác suất tham khảo.")
        if context.get("interactions"):
            factors.append("Có lịch sử tương tác gần đây làm bằng chứng cá nhân hóa.")
        if context.get("campaigns"):
            factors.append("Có chiến dịch phù hợp để gợi ý ưu đãi.")
        return factors or ["Cần thêm dữ liệu để đưa ra khuyến nghị tự tin hơn."]

    def _money(self, amount: int) -> str:
        if amount >= 1_000_000_000:
            value = amount / 1_000_000_000
            return f"{value:g} tỷ VND"
        return f"{amount / 1_000_000:g} triệu VND"

    def _date_vi(self, iso_date: str) -> str:
        year, month, day = iso_date.split("-")
        return f"{day}/{month}/{year}"
