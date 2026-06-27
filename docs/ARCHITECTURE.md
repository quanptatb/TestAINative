# Kiến trúc AI-native Bank A CRM Copilot

## Luồng dữ liệu

```text
RM chat UI
  -> /api/chat
  -> CopilotOrchestrator
  -> MCPContextServer tools
  -> Prompt crm_copilot_v1 + JSON schema
  -> OpenAI Responses API nếu có OPENAI_API_KEY
  -> Guardrail validation
  -> Local structured fallback nếu model lỗi hoặc output invalid
  -> Audit JSONL không lưu nguyên văn nội dung chat
  -> UI hiển thị answer, action, draft, source, trace
```

## Vì sao không phải CRUD

Ứng dụng không tạo màn hình quản lý khách hàng kiểu truyền thống. Người dùng bắt đầu bằng ngôn ngữ tự nhiên tiếng Việt. Agent tự phân loại intent, truy xuất context từ nhiều module CRM, lập luận next-best-action, sinh draft cần duyệt, và trả kết quả có nguồn.

## MCP-style context layer

`bank_ai_crm/crm/mcp_server.py` đóng vai trò MCP server mô phỏng:

- `crm.deposits.maturing` đọc khách hàng và sản phẩm tiền gửi.
- `crm.customers.get360` nạp hồ sơ 360 độ.
- `crm.interactions.list` lấy lịch sử tương tác.
- `crm.opportunities.list` lấy cơ hội bán hàng.
- `crm.campaigns.match` ghép chiến dịch phù hợp.
- `crm.drafts.email` và `crm.drafts.call_script` tạo hành động cần duyệt.

Mỗi tool trả `mcp_actions` và `sources` để RM và ban giám khảo thấy agent đã chuyển context qua module nào.

## Structured output

Mọi phản hồi AI phải tuân thủ `bank_ai_crm/ai/schemas/copilot_response.schema.json`, gồm:

- intent
- answer
- confidence
- next_actions
- drafts
- mcp_actions
- sources
- safety_notes
- trace

Validator chặn endpoint/tool ngoài allowlist, thiếu field bắt buộc, confidence sai khoảng, draft thiếu approval, và chỉ dẫn không an toàn.

## LLM và fallback

Khi có `OPENAI_API_KEY`, backend gọi OpenAI Responses API ở JSON schema mode. Nếu không có key, timeout, rate limit, invalid JSON hoặc schema fail, app dùng local structured fallback dựa trên retrieval và rule planner. Fallback vẫn ghi `fallback_used=true`, có trace, có source, và không tự gửi nội dung ra ngoài.

## Audit log

`logs/ai_audit.jsonl` ghi:

- thời gian
- session
- hash tin nhắn
- prompt/schema version
- intent
- confidence
- tool MCP đã gọi
- nguồn CRM
- trạng thái validation

Audit log không lưu nguyên văn tin nhắn để giảm rủi ro dữ liệu cá nhân trong pilot.
