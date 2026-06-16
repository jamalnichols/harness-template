#!/usr/bin/env python3
"""Stop hook that nudges Codex away from false completion.

The hook intentionally looks for explicit shipping/completion claims rather
than broad substrings. It requires evidence signals, not generic confidence.
"""
from __future__ import annotations
import json, os, re, sys
from pathlib import Path

COMPLETION_CLAIMS = (
    r"(^|\n)\s*(done|finished|shipped|implemented)\b",
    r"\bready\s+(for review|for handoff|to merge|to ship)\b",
    r"\b(work|task|slice|feature|fix|implementation)\s+is\s+(done|complete|finished|ready)\b",
    r"\b(this|it)\s+(is\s+)?(done|complete|finished|ready)\b",
    r"\b[a-z0-9][^\n.]{0,80}\s+(is|was)\s+(fixed|resolved)\b",
)

COMPLETION_CONTRACT_FIELDS = (
    "Intended claim",
    "Falsifier",
    "Required evidence",
    "Evidence collected",
    "Evidence gap",
    "Allowed final claim",
    "Files & gates",
)

PLACEHOLDER_BRACKET_RE = re.compile(r"\[[A-Za-z][^\]\n]{2,80}\](?!\()")
PLACEHOLDER_DATE_RE = re.compile(r"\bYYYY-MM-DD\b")
PLAN_STATUS_TEMPLATE_RE = re.compile(r"^Plan status:\s*template\s*$", re.MULTILINE | re.IGNORECASE)

def claims_completion(message: str) -> bool:
    message = message.lower()
    negated_claim = (
        r"\b(without|not|never)\s+(claiming|calling|saying|marking)[^\n.]{0,80}\b(done|complete|finished|ready|fixed|resolved)\b"
        r"|\b(do not|don't)\s+(claim|call|say|mark)[^\n.]{0,80}\b(done|complete|finished|ready|fixed|resolved)\b"
        r"|\bnot\s+(done|complete|finished|ready|fixed|resolved)\b"
    )
    if re.search(negated_claim, message):
        return False
    return any(re.search(pattern, message) for pattern in COMPLETION_CLAIMS)

def section_body(text: str, section: str) -> str:
    match = re.search(
        rf"^## {re.escape(section)}\s*(.*?)(?:\n## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match else ""

def field_body(section_text: str, field: str) -> str:
    label_pattern = "|".join(re.escape(label) for label in COMPLETION_CONTRACT_FIELDS)
    match = re.search(
        rf"^{re.escape(field)}:\s*(.*?)(?=^(?:{label_pattern}):\s*|\Z)",
        section_text,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match else ""

def has_real_contract_content(value: str, *, allow_none: bool = False) -> bool:
    for raw_line in value.splitlines():
        line = raw_line.strip()
        line = re.sub(r"^[-*]\s+", "", line)
        line = re.sub(r"^\d+\.\s+", "", line)
        if not line:
            continue
        if PLACEHOLDER_DATE_RE.search(line) or PLACEHOLDER_BRACKET_RE.search(line):
            continue
        normalized = line.lower().strip(" .;:")
        if allow_none and normalized in {"none", "no gap", "no gaps"}:
            return True
        if normalized in {"none", "n/a", "na", "not applicable", "todo", "tbd", "pending"}:
            continue
        if normalized.startswith(("pending", "todo", "tbd")):
            continue
        return True
    return False

def is_none_gap(value: str) -> bool:
    return value.strip().lower().strip(" .;:") in {"none", "no gap", "no gaps"}

def normalize_claim(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", value.lower())).strip()

def load_completion_contract(root: Path) -> tuple[dict[str, str], list[str]]:
    plan_path = root / "docs/agent/exec-plans/active/current.md"
    if not plan_path.exists():
        return {}, ["active execution plan is missing, so the Completion Contract cannot be checked"]

    plan_text = plan_path.read_text()
    if PLAN_STATUS_TEMPLATE_RE.search(plan_text):
        return {"Evidence gap": "none"}, []

    contract = section_body(plan_text, "Completion Contract")
    if not contract:
        return {}, ["active execution plan missing required section: Completion Contract"]

    fields: dict[str, str] = {}
    errors: list[str] = []
    for field in COMPLETION_CONTRACT_FIELDS:
        body = field_body(contract, field)
        fields[field] = body
        if not has_real_contract_content(body, allow_none=(field == "Evidence gap")):
            errors.append(f"Completion Contract has no real content for: {field}")
    return fields, errors

def message_communicates_downgrade(message: str, allowed_claim: str, evidence_gap: str) -> bool:
    message_norm = normalize_claim(message)
    allowed_norm = normalize_claim(allowed_claim)
    gap_norm = normalize_claim(evidence_gap)
    if allowed_norm and allowed_norm in message_norm:
        return True
    if gap_norm and gap_norm in message_norm:
        return True
    return False

def block(reason: str) -> int:
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0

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
        return block("Before calling work complete, provide changed files, tests/commands run, verification result, unresolved risks/caveats, PROGRESS.md update status, and active plan/feature state. Missing signals: " + ", ".join(missing) + ".")

    root = Path(os.environ.get("HARNESS_ROOT") or os.getcwd()).resolve()
    contract, contract_errors = load_completion_contract(root)
    if contract_errors:
        return block("Before making a completion/fix/ready claim, fill the active plan Completion Contract. " + "; ".join(contract_errors) + ".")

    evidence_gap = contract.get("Evidence gap", "")
    if not is_none_gap(evidence_gap):
        allowed_claim = contract.get("Allowed final claim", "")
        if not message_communicates_downgrade(message, allowed_claim, evidence_gap):
            return block(
                "Active plan records an evidence gap, so the final answer must clearly communicate the downgraded claim/caveat. "
                "Allowed final claim: "
                + allowed_claim
                + ". Evidence gap: "
                + evidence_gap
                + "."
            )
    print(json.dumps({"continue": True}))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
