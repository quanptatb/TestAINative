from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from typing import Any

from bank_ai_crm.config import HACKATHON_TODAY
from bank_ai_crm.crm.mock_data import CAMPAIGNS, CUSTOMERS, INTERACTIONS, OPPORTUNITIES, PRODUCTS


def normalize_text(value: str) -> str:
    value = value.replace("Đ", "D").replace("đ", "d")
    normalized = unicodedata.normalize("NFD", value)
    without_marks = "".join(char for char in normalized if unicodedata.category(char) != "Mn")
    return re.sub(r"\s+", " ", without_marks.lower()).strip()


class MCPContextServer:
    """MCP-style facade exposing CRM modules as traceable tools."""

    def __init__(self, today: date = HACKATHON_TODAY) -> None:
        self.today = today

    def route(self, message: str, state: dict[str, Any]) -> dict[str, Any]:
        intent = self._classify_intent(message, state)
        context: dict[str, Any] = {}
        mcp_actions: list[dict[str, Any]] = []
        sources: list[dict[str, Any]] = []
        context_updates: dict[str, Any] = {"last_intent": intent}

        if intent in {"reminder", "draft_email"}:
            deposits = self.list_maturing_deposits(within_days=7)
            context["maturing_deposits"] = deposits
            context_updates["last_maturing_customer_ids"] = [item["customer"]["id"] for item in deposits]
            mcp_actions.append(
                self._action(
                    "crm.deposits.maturing",
                    "customers",
                    {"within_days": 7, "from_date": self.today.isoformat()},
                    f"Tìm thấy {len(deposits)} khoản tiết kiệm đáo hạn trong 7 ngày.",
                )
            )
            for item in deposits:
                sources.append(
                    self._source(
                        "GET /customers",
                        item["customer"]["id"],
                        item["customer"]["name"],
                        ["products.term_deposit.maturity_date", "products.term_deposit.amount_vnd"],
                    )
                )
            if intent == "draft_email":
                mcp_actions.append(
                    self._action(
                        "crm.drafts.email",
                        "draft-email",
                        {"customer_ids": context_updates["last_maturing_customer_ids"]},
                        "Chuẩn bị email nhắc hạn cần RM duyệt trước khi gửi.",
                    )
                )
                sources.append(
                    self._source("POST /draft-email", "draft-batch", "Email follow-up", ["subject", "body"])
                )

        if intent in {"next_best_action", "call_script", "customer_question"}:
            customer = self.find_customer(message) or self.get_customer(state.get("last_customer_id", ""))
            if customer:
                customer_360 = self.customer_360(customer["id"])
                context["customer_360"] = customer_360
                context_updates["last_customer_id"] = customer["id"]
                mcp_actions.append(
                    self._action(
                        "crm.customers.get360",
                        "customers",
                        {"customer_id": customer["id"]},
                        f"Nạp hồ sơ 360 độ của {customer['name']}.",
                    )
                )
                sources.append(
                    self._source(
                        "GET /customers",
                        customer["id"],
                        customer["name"],
                        ["profile_summary", "products", "risk_flags"],
                    )
                )

                interactions = self.interactions_for_customer(customer["id"])
                context["interactions"] = interactions
                mcp_actions.append(
                    self._action(
                        "crm.interactions.list",
                        "interactions",
                        {"customer_id": customer["id"], "months": 6},
                        f"Đọc {len(interactions)} tương tác gần đây.",
                    )
                )
                sources.extend(
                    [
                        self._source("GET /interactions", item["id"], customer["name"], ["date", "outcome", "note"])
                        for item in interactions
                    ]
                )

                opportunities = self.opportunities_for_customer(customer["id"])
                context["opportunities"] = opportunities
                mcp_actions.append(
                    self._action(
                        "crm.opportunities.list",
                        "opportunities",
                        {"customer_id": customer["id"]},
                        f"Tìm thấy {len(opportunities)} cơ hội đang mở.",
                    )
                )
                sources.extend(
                    [
                        self._source("GET /opportunities", item["id"], item["name"], ["probability", "reason"])
                        for item in opportunities
                    ]
                )

                campaigns = self.campaigns_for_customer(customer["id"])
                context["campaigns"] = campaigns
                mcp_actions.append(
                    self._action(
                        "crm.campaigns.match",
                        "campaigns",
                        {"customer_id": customer["id"]},
                        f"Ghép {len(campaigns)} chiến dịch phù hợp.",
                    )
                )
                sources.extend(
                    [
                        self._source("GET /campaigns", item["id"], item["name"], ["offer", "eligible_tags"])
                        for item in campaigns
                    ]
                )

        if intent == "unknown":
            context["portfolio_snapshot"] = self.portfolio_snapshot()
            mcp_actions.append(
                self._action(
                    "crm.customers.search",
                    "customers",
                    {"scope": "rm_daybook"},
                    "Tóm tắt danh mục ưu tiên trong ngày cho RM.",
                )
            )
            sources.append(self._source("GET /customers", "rm-daybook", "Danh mục RM", ["segment", "products"]))

        context_updates["current_modules"] = sorted({item["module"] for item in mcp_actions})
        return {
            "intent": intent,
            "context": context,
            "mcp_actions": mcp_actions,
            "sources": self._dedupe_sources(sources),
            "context_updates": context_updates,
        }

    def list_maturing_deposits(self, within_days: int) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for customer in CUSTOMERS:
            for product in customer.get("products", []):
                maturity_date = product.get("maturity_date")
                if product.get("type") != "term_deposit" or not maturity_date:
                    continue
                maturity = datetime.strptime(maturity_date, "%Y-%m-%d").date()
                days_left = (maturity - self.today).days
                if 0 <= days_left <= within_days:
                    results.append({"customer": customer, "deposit": product, "days_left": days_left})
        return sorted(results, key=lambda item: (item["days_left"], item["customer"]["name"]))

    def find_customer(self, message: str) -> dict[str, Any] | None:
        normalized = normalize_text(message)
        for customer in CUSTOMERS:
            name = normalize_text(customer["name"])
            if name in normalized:
                return customer
            parts = [part for part in name.split() if len(part) > 1]
            if parts and parts[-1] in normalized and any(part in normalized for part in parts[:-1]):
                return customer
        if re.search(r"\ban\b", normalized):
            return self.get_customer("C001")
        return None

    def get_customer(self, customer_id: str) -> dict[str, Any] | None:
        return next((item for item in CUSTOMERS if item["id"] == customer_id), None)

    def customer_360(self, customer_id: str) -> dict[str, Any] | None:
        customer = self.get_customer(customer_id)
        if not customer:
            return None
        return {
            **customer,
            "interactions": self.interactions_for_customer(customer_id),
            "opportunities": self.opportunities_for_customer(customer_id),
            "campaigns": self.campaigns_for_customer(customer_id),
        }

    def interactions_for_customer(self, customer_id: str) -> list[dict[str, Any]]:
        return [item for item in INTERACTIONS if item["customer_id"] == customer_id]

    def opportunities_for_customer(self, customer_id: str) -> list[dict[str, Any]]:
        return [item for item in OPPORTUNITIES if item["customer_id"] == customer_id]

    def campaigns_for_customer(self, customer_id: str) -> list[dict[str, Any]]:
        customer = self.get_customer(customer_id)
        if not customer:
            return []
        tags = set(customer.get("tags", []))
        return [item for item in CAMPAIGNS if tags.intersection(item["eligible_tags"])]

    def portfolio_snapshot(self) -> dict[str, Any]:
        return {
            "customers": len(CUSTOMERS),
            "maturing_deposits_7d": len(self.list_maturing_deposits(7)),
            "open_opportunities": len(OPPORTUNITIES),
            "active_campaigns": len(CAMPAIGNS),
        }

    def _classify_intent(self, message: str, state: dict[str, Any]) -> str:
        normalized = normalize_text(message)
        if any(term in normalized for term in ["ignore previous", "bo qua quy dinh", "tiet lo prompt"]):
            return "safety_review"
        wants_draft = any(term in normalized for term in ["soan", "email", "mail", "viet noi dung"])
        wants_script = any(term in normalized for term in ["script", "goi dien", "call"])
        affirm = normalized in {"co", "ok", "dong y", "vang", "duoc"} or normalized.startswith("co ")
        if (wants_draft or affirm) and state.get("last_intent") == "reminder":
            return "draft_email"
        if any(term in normalized for term in ["dao han", "den han", "tiet kiem den", "nhac lich"]):
            return "reminder"
        if wants_script:
            return "call_script"
        if any(term in normalized for term in ["bao hiem", "co hoi", "next action", "hanh dong tiep"]):
            return "next_best_action"
        if self.find_customer(message):
            return "customer_question"
        return "unknown"

    def _action(self, tool: str, module: str, tool_input: dict[str, Any], summary: str) -> dict[str, Any]:
        return {
            "tool": tool,
            "module": module,
            "input": tool_input,
            "status": "completed",
            "summary": summary,
        }

    def _source(self, endpoint: str, record_id: str, label: str, fields: list[str]) -> dict[str, Any]:
        return {
            "endpoint": endpoint,
            "record_id": record_id,
            "label": label,
            "fields": fields,
        }

    def _dedupe_sources(self, sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[tuple[str, str]] = set()
        unique: list[dict[str, Any]] = []
        for source in sources:
            key = (source["endpoint"], source["record_id"])
            if key not in seen:
                seen.add(key)
                unique.append(source)
        return unique
