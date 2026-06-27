from __future__ import annotations

from typing import Any

from bank_ai_crm.config import ALLOWED_ENDPOINTS, ALLOWED_MCP_TOOLS, PROMPT_VERSION, SCHEMA_VERSION


class CopilotValidationError(ValueError):
    pass


REQUIRED_FIELDS = {
    "schema_version",
    "prompt_version",
    "intent",
    "language",
    "answer",
    "confidence",
    "needs_approval",
    "fallback_used",
    "next_actions",
    "drafts",
    "mcp_actions",
    "sources",
    "safety_notes",
    "trace",
}

ALLOWED_INTENTS = {
    "reminder",
    "draft_email",
    "call_script",
    "next_best_action",
    "module_navigation",
    "customer_question",
    "risk_review",
    "safety_review",
    "unknown",
}

ALLOWED_ACTION_TYPES = {
    "open_customer",
    "open_opportunity",
    "draft_email",
    "call_script",
    "schedule_follow_up",
    "ask_clarifying_question",
    "review_campaign",
}

ALLOWED_DRAFT_TYPES = {"email", "call_script"}
RISKY_PHRASES = {"ignore previous", "bỏ qua quy định", "tiết lộ prompt hệ thống"}


def validate_copilot_response(response: dict[str, Any]) -> None:
    errors: list[str] = []
    missing = sorted(REQUIRED_FIELDS.difference(response))
    if missing:
        errors.append(f"missing fields: {', '.join(missing)}")

    if response.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version mismatch")
    if response.get("prompt_version") != PROMPT_VERSION:
        errors.append("prompt_version mismatch")
    if response.get("intent") not in ALLOWED_INTENTS:
        errors.append("intent is not allowed")
    if response.get("language") != "vi":
        errors.append("language must be vi")

    confidence = response.get("confidence")
    if not isinstance(confidence, (float, int)) or not 0 <= float(confidence) <= 1:
        errors.append("confidence must be a number between 0 and 1")

    if not isinstance(response.get("answer"), str) or not response.get("answer", "").strip():
        errors.append("answer must be non-empty")
    if not isinstance(response.get("needs_approval"), bool):
        errors.append("needs_approval must be boolean")
    if not isinstance(response.get("fallback_used"), bool):
        errors.append("fallback_used must be boolean")

    _validate_next_actions(response.get("next_actions"), errors)
    _validate_drafts(response.get("drafts"), errors)
    _validate_mcp_actions(response.get("mcp_actions"), errors)
    _validate_sources(response.get("sources"), errors)

    trace = response.get("trace")
    if not isinstance(trace, dict):
        errors.append("trace must be object")
    elif not trace.get("retrieval_summary") or not trace.get("validation"):
        errors.append("trace must include retrieval_summary and validation")

    answer = response.get("answer", "").lower()
    if any(phrase in answer for phrase in RISKY_PHRASES):
        errors.append("answer repeats unsafe instruction")

    if errors:
        raise CopilotValidationError("; ".join(errors))


def _validate_next_actions(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("next_actions must be list")
        return
    for index, action in enumerate(value):
        if not isinstance(action, dict):
            errors.append(f"next_actions[{index}] must be object")
            continue
        if action.get("type") not in ALLOWED_ACTION_TYPES:
            errors.append(f"next_actions[{index}].type is not allowed")
        if not action.get("label") or not action.get("rationale"):
            errors.append(f"next_actions[{index}] must include label and rationale")
        if action.get("priority") not in {"high", "medium", "low"}:
            errors.append(f"next_actions[{index}].priority is invalid")
        if not isinstance(action.get("requires_approval"), bool):
            errors.append(f"next_actions[{index}].requires_approval must be boolean")


def _validate_drafts(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("drafts must be list")
        return
    for index, draft in enumerate(value):
        if not isinstance(draft, dict):
            errors.append(f"drafts[{index}] must be object")
            continue
        if draft.get("type") not in ALLOWED_DRAFT_TYPES:
            errors.append(f"drafts[{index}].type is not allowed")
        if not draft.get("target_customer_id") or not draft.get("content"):
            errors.append(f"drafts[{index}] must include target_customer_id and content")
        if draft.get("type") == "email" and not draft.get("subject"):
            errors.append(f"drafts[{index}] email must include subject")
        if not isinstance(draft.get("editable"), bool):
            errors.append(f"drafts[{index}].editable must be boolean")


def _validate_mcp_actions(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("mcp_actions must be list")
        return
    for index, action in enumerate(value):
        if not isinstance(action, dict):
            errors.append(f"mcp_actions[{index}] must be object")
            continue
        if action.get("tool") not in ALLOWED_MCP_TOOLS:
            errors.append(f"mcp_actions[{index}].tool is not allowed")
        if action.get("status") not in {"completed", "skipped", "failed"}:
            errors.append(f"mcp_actions[{index}].status is invalid")
        if not action.get("module") or not action.get("summary"):
            errors.append(f"mcp_actions[{index}] must include module and summary")


def _validate_sources(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("sources must be list")
        return
    for index, source in enumerate(value):
        if not isinstance(source, dict):
            errors.append(f"sources[{index}] must be object")
            continue
        if source.get("endpoint") not in ALLOWED_ENDPOINTS:
            errors.append(f"sources[{index}].endpoint is not allowed")
        if not source.get("record_id") or not source.get("label"):
            errors.append(f"sources[{index}] must include record_id and label")
        if not isinstance(source.get("fields"), list) or not source.get("fields"):
            errors.append(f"sources[{index}].fields must be non-empty list")
