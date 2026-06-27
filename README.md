# Bank A CRM AI Copilot

Ứng dụng demo AI-native cho đề bài Vietnam Innovation Challenge 2026: AI Agent tiếng Việt hỗ trợ Relationship Manager trong CRM Bank A.

## Chạy local

```powershell
python app.py
```

Mở `http://127.0.0.1:8000`.

Nếu có API key:

```powershell
$env:OPENAI_API_KEY="..."
$env:OPENAI_MODEL="gpt-4.1-mini"
python app.py
```

Không có API key, app vẫn chạy bằng local structured fallback có validation, trace và audit log.

## Demo 90 giây

1. Gửi: `Nhắc tôi những khách hàng có tiết kiệm đến hạn trong tuần này`
2. Bấm hoặc gửi: `Có, soạn email cá nhân hóa cho các khách hàng đó`
3. Gửi: `Khách Nguyễn Văn An có cơ hội mua bảo hiểm nào phù hợp không?`

Điểm cần cho ban giám khảo thấy:

- Agent hiểu tiếng Việt nghiệp vụ RM/KH.
- Agent chuyển context qua khách hàng, tương tác, cơ hội, chiến dịch.
- Mỗi câu trả lời có nguồn CRM và trace MCP.
- Email/script sinh ra là draft cần RM duyệt, không tự gửi.
- Có fallback khi LLM lỗi và audit log cho quyết định AI.

## Cấu trúc AI-native

```text
app.py                         HTTP server và API /api/chat
web/                           Chat UI tiếng Việt cho RM
bank_ai_crm/crm/               CRM sandbox data và MCP-style tools
bank_ai_crm/ai/prompts/        Prompt versioned
bank_ai_crm/ai/schemas/        JSON schema cho output AI
bank_ai_crm/ai/services/       Orchestrator và LLM client
bank_ai_crm/ai/guardrails/     Validation rules
bank_ai_crm/audit/             Traceable AI decision logs
bank_ai_crm/ai/evals/          Sample evaluation cases
tests/                         Unit tests cho workflow AI
docs/ARCHITECTURE.md           Tài liệu kiến trúc
```

## Kiểm thử

```powershell
python -m unittest discover -s tests
python -m bank_ai_crm.ai.evals.run_evals
```

## AI-native checklist

- AI workflow là lõi sản phẩm: chat -> retrieval -> planning -> structured decision -> reviewable draft.
- Prompt được tách riêng tại `bank_ai_crm/ai/prompts/crm_copilot_v1.md`.
- Output có JSON schema tại `bank_ai_crm/ai/schemas/copilot_response.schema.json`.
- Guardrails ở `bank_ai_crm/ai/guardrails/validator.py`.
- Fallback ở `CopilotOrchestrator._fallback_response`.
- Audit log ở `logs/ai_audit.jsonl`.
- Evals mẫu ở `bank_ai_crm/ai/evals/eval_cases.json`.
