from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any


class LLMUnavailable(RuntimeError):
    pass


class OpenAIJsonClient:
    """OpenAI JSON client with no third-party dependency.

    The app is fully runnable without an API key; when OPENAI_API_KEY is present,
    this client asks the model for strict structured output and the orchestrator
    validates it before display.
    """

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self.timeout_seconds = float(os.getenv("LLM_TIMEOUT_SECONDS", "12"))

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def generate_json(
        self,
        *,
        system_prompt: str,
        user_payload: dict[str, Any],
        response_schema: dict[str, Any],
    ) -> dict[str, Any]:
        if not self.configured:
            raise LLMUnavailable("OPENAI_API_KEY is not configured")

        payload = {
            "model": self.model,
            "input": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "crm_copilot_response",
                    "schema": response_schema,
                    "strict": True,
                }
            },
        }
        request = urllib.request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise LLMUnavailable(f"LLM request failed: {exc}") from exc

        text = data.get("output_text") or self._extract_text(data)
        if not text:
            raise LLMUnavailable("LLM returned no text")
        return json.loads(text)

    def _extract_text(self, value: Any) -> str:
        if isinstance(value, dict):
            if value.get("type") in {"output_text", "text"} and isinstance(value.get("text"), str):
                return value["text"]
            for child in value.values():
                found = self._extract_text(child)
                if found:
                    return found
        if isinstance(value, list):
            for child in value:
                found = self._extract_text(child)
                if found:
                    return found
        return ""
