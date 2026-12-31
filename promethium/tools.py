"""Explicit capabilities. Demo tools never send email or push to GitHub."""
import ast
from .schema import AgentSpec

class PermissionDenied(RuntimeError):
    pass

POLICY = {
    "billing": "Acknowledge the charge; ask a specialist to check order and payment status. Never promise a refund.",
    "account": "Direct the customer to the account recovery flow. Never request passwords.",
    "technical": "Ask for the failure details without personal or secret information; route to support.",
    "general": "Acknowledge the request and route it to the support team.",
}
BAD_CODE = 'def count_vowels(text: str) -> int:\n    return sum(ch in "aeiou" for ch in text)\n'
GOOD_CODE = 'def count_vowels(text: str) -> int:\n    return sum(ch.lower() in "aeiou" for ch in text)\n'

class ToolRegistry:
    def __init__(self, spec: AgentSpec):
        self.spec = spec

    def _require(self, name: str) -> None:
        if name not in self.spec.tools:
            raise PermissionDenied(f"Tool not permitted: {name}")

    def read_inbox(self, event: str) -> str:
        self._require("read_inbox")
        return event

    def knowledge(self) -> dict[str, str]:
        self._require("knowledge")
        return POLICY.copy()

    def draft_reply(self, draft: str) -> str:
        self._require("draft_reply")
        return draft.strip()

    def write_code(self, attempt: int, feedback: list[str]) -> str:
        self._require("write_code")
        # Fixed, trusted fixtures: deliberately fail uppercase test on attempt one.
        # This is not execution of arbitrary model-generated Python.
        return GOOD_CODE if attempt > 1 and feedback else BAD_CODE

    def run_qa(self, artifact: str) -> dict:
        self._require("run_qa")
        # Fail closed. Only these two exact, reviewed fixture strings may run.
        if artifact not in (BAD_CODE, GOOD_CODE):
            return {"passed": False, "cases": [], "feedback": "Artifact was not an approved sandbox fixture."}
        ast.parse(artifact)
        namespace: dict = {"__builtins__": {"sum": sum, "str": str, "int": int}}
        exec(compile(artifact, "<trusted-fixture>", "exec"), namespace, namespace)
        cases = [("", 0), ("Hello", 2), ("AEIOU", 5), ("rhythm", 0), ("a b C", 1)]
        results = []
        for text, expected in cases:
            actual = namespace["count_vowels"](text)
            results.append({"input": text, "expected": expected, "actual": actual, "passed": actual == expected})
        failures = [f"{r['input']!r}: expected {r['expected']}, received {r['actual']}" for r in results if not r["passed"]]
        return {"passed": not failures, "cases": results, "feedback": "; ".join(failures)}
