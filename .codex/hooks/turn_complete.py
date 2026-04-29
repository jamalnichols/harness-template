#!/usr/bin/env python3
"""Stop hook that nudges Codex away from false completion.

The hook intentionally looks for explicit shipping/completion claims rather
than broad substrings. It requires evidence signals, not generic confidence.
"""
from __future__ import annotations
import json, re, sys

COMPLETION_CLAIMS = (
    r"(^|\n)\s*(done|finished|shipped|implemented)\b",
    r"\bready\s+(for review|for handoff|to merge|to ship)\b",
    r"\b(work|task|slice|feature|fix|implementation)\s+is\s+(done|complete|finished|ready)\b",
    r"\b(this|it)\s+(is\s+)?(done|complete|finished|ready)\b",
)

def claims_completion(message: str) -> bool:
    message = message.lower()
    negated_claim = (
        r"\b(without|not|never)\s+(claiming|calling|saying|marking)[^\n.]{0,80}\b(done|complete|finished|ready)\b"
        r"|\b(do not|don't)\s+(claim|call|say|mark)[^\n.]{0,80}\b(done|complete|finished|ready)\b"
        r"|\bnot\s+(done|complete|finished|ready)\b"
    )
    if re.search(negated_claim, message):
        return False
    return any(re.search(pattern, message) for pattern in COMPLETION_CLAIMS)

def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        print(json.dumps({"continue": True}))
        return 0
    message = payload.get("last_assistant_message") or ""
    lower = message.lower()
    if not claims_completion(lower):
        print(json.dumps({"continue": True}))
        return 0
    required = {
        "changed files": r"changed files|files changed|diff|git status",
        "verification": r"tests? run|verification|validated|commands run|smoke|build|lint|typecheck|release-check",
        "risks": r"risk|caveat|blocker|unresolved",
        "progress": r"progress\.md|progress notes|progress update|progress status",
        "plan/feature state": r"active plan|execution plan|feature_list|feature tracker|feature state",
    }
    missing = [name for name, pattern in required.items() if not re.search(pattern, lower)]
    if missing:
        print(json.dumps({"decision": "block", "reason": "Before calling work complete, provide changed files, tests/commands run, verification result, unresolved risks/caveats, PROGRESS.md update status, and active plan/feature state. Missing signals: " + ", ".join(missing) + "."}))
        return 0
    print(json.dumps({"continue": True}))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
