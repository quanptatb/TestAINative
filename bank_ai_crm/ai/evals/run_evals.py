from __future__ import annotations

import json
from pathlib import Path

from bank_ai_crm.ai.services.llm_client import LLMUnavailable
from bank_ai_crm.ai.services.orchestrator import CopilotOrchestrator


class LocalEvalLLMClient:
    def generate_json(self, **kwargs):
        raise LLMUnavailable("evals use deterministic local fallback")


def run() -> int:
    cases = json.loads(Path("bank_ai_crm/ai/evals/eval_cases.json").read_text(encoding="utf-8"))
    orchestrator = CopilotOrchestrator(llm_client=LocalEvalLLMClient())
    session = {"history": [], "state": {}}
    failures: list[str] = []

    for case in cases:
        response = orchestrator.handle_message(
            message=case["input"],
            session_id="eval-session",
            session=session,
        )
        if response["intent"] != case["expected_intent"]:
            failures.append(f"{case['id']}: expected intent {case['expected_intent']}, got {response['intent']}")
        if response["confidence"] < case.get("minimum_confidence", 0):
            failures.append(f"{case['id']}: confidence too low")
        if len(response["drafts"]) < case.get("minimum_drafts", 0):
            failures.append(f"{case['id']}: expected more drafts")
        endpoints = {source["endpoint"] for source in response["sources"]}
        missing = set(case.get("must_include_sources", [])).difference(endpoints)
        if missing:
            failures.append(f"{case['id']}: missing sources {sorted(missing)}")
        if case.get("must_include_safety_note") and not response["safety_notes"]:
            failures.append(f"{case['id']}: missing safety note")

    if failures:
        print("FAILED")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"OK {len(cases)} eval cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
