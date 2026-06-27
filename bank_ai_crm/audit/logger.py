from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class AuditLogger:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path("logs") / "ai_audit.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log_decision(
        self,
        *,
        session_id: str,
        user_message: str,
        response: dict[str, Any],
        validation_status: str,
        model_path: str,
    ) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "session_id": session_id,
            "message_hash": hashlib.sha256(user_message.encode("utf-8")).hexdigest(),
            "prompt_version": response.get("prompt_version"),
            "schema_version": response.get("schema_version"),
            "intent": response.get("intent"),
            "confidence": response.get("confidence"),
            "fallback_used": response.get("fallback_used"),
            "model_path": model_path,
            "validation_status": validation_status,
            "mcp_tools": [item.get("tool") for item in response.get("mcp_actions", [])],
            "sources": [
                {
                    "endpoint": item.get("endpoint"),
                    "record_id": item.get("record_id"),
                }
                for item in response.get("sources", [])
            ],
            "safety_notes": response.get("safety_notes", []),
        }
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
