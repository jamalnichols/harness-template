#!/usr/bin/env python3
"""Validate harness state that agents often forget to maintain."""
from __future__ import annotations
import argparse, json, os, re, sys
from pathlib import Path

REQUIRED_PLAN_SECTIONS = (
    "Slice validation",
    "File routing contract",
    "Subagent plan",
    "Decision log impact",
    "Completion Claim Contract",
    "Verification evidence required",
    "Evidence log",
)

ROUTING_CONTRACT_FIELDS = (
    "Required files to read before editing",
    "Allowed files to edit",
    "Required commands to run",
    "Docs that must be updated",
    "Gates not applicable, with reasons",
)

COMPLETION_CONTRACT_FIELDS = (
    "Intended claim",
    "What would make this false",
    "Claim boundary",
    "Required evidence",
    "Evidence collected",
    "Evidence gap",
    "Allowed final claim",
)

PLACEHOLDER_PATTERNS = (
    "replace-with-project-name",
    "Replace with the first bounded shippable feature",
    "Plan status: template",
    "[Human problem",
    "[One bounded",
    "[Command, browser flow",
)

DOC_STUB_TARGETS = (
    "docs/agent/PRODUCT_BRIEF.md",
    "docs/agent/ARCHITECTURE.md",
    "docs/agent/RELIABILITY.md",
    "docs/agent/DECISIONS.md",
    "docs/agent/FRONTEND.md",
)

PLACEHOLDER_BRACKET_RE = re.compile(r"\[[A-Za-z][^\]\n]{2,80}\](?!\()")
PLACEHOLDER_DATE_RE = re.compile(r"\bYYYY-MM-DD\b")


def load_json(path: Path, errors: list[str]) -> dict:
    if not path.exists():
        errors.append(f"missing {path}")
        return {}
    try:
        return json.loads(path.read_text())
    except Exception as exc:
        errors.append(f"{path}: JSON parse failed: {exc}")
        return {}


def parse_plan(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    text = path.read_text()
    result = {"text": text}
    for key in ("Plan status", "Feature ID", "Product spec", "Last updated"):
        match = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
        if match:
            result[key.lower().replace(" ", "_")] = match.group(1).strip()
    evidence_match = re.search(r"^## Evidence log\s*(.*?)(?:\n## |\Z)", text, re.MULTILINE | re.DOTALL)
    result["evidence_log"] = evidence_match.group(1).strip() if evidence_match else ""
    return result


def section_body(text: str, section: str) -> str:
    match = re.search(
        rf"^## {re.escape(section)}\s*(.*?)(?:\n## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match else ""


def field_body(section_text: str, field: str, labels: tuple[str, ...]) -> str:
    label_pattern = "|".join(re.escape(label) for label in labels)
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


def allowed_claim_is_narrower(intended: str, allowed: str) -> bool:
    intended_norm = normalize_claim(intended)
    allowed_norm = normalize_claim(allowed)
    if not intended_norm or not allowed_norm or intended_norm == allowed_norm:
        return False
    allowed_lower = allowed.lower()
    downgrade_markers = (
        "not verified",
        "unverified",
        "not live-verified",
        "not tested",
        "not deployed",
        "not released",
        "not complete",
        "not done",
        "without",
        "only",
        "local",
        "pending",
        "needs",
        "remains",
        "still",
        "cannot",
        "can't",
        "caveat",
        "gap",
    )
    return any(marker in allowed_lower for marker in downgrade_markers)


def routing_contract_errors(plan_text: str) -> list[str]:
    errors: list[str] = []
    contract = section_body(plan_text, "File routing contract")
    if not contract:
        return []
    for field in ROUTING_CONTRACT_FIELDS:
        body = field_body(contract, field, ROUTING_CONTRACT_FIELDS)
        if not has_real_contract_content(body):
            errors.append(f"active execution plan File routing contract has no real content for: {field}")
    return errors


def completion_claim_contract_errors(plan_text: str, plan_status: str) -> list[str]:
    errors: list[str] = []
    contract = section_body(plan_text, "Completion Claim Contract")
    if not contract:
        return []

    fields: dict[str, str] = {}
    for field in COMPLETION_CONTRACT_FIELDS:
        body = field_body(contract, field, COMPLETION_CONTRACT_FIELDS)
        fields[field] = body
        if not has_real_contract_content(body, allow_none=(field == "Evidence gap")):
            errors.append(f"active execution plan Completion Claim Contract has no real content for: {field}")

    status = plan_status.lower().strip()
    if status in {"passing", "complete", "done", "ready"}:
        evidence = fields.get("Evidence collected", "")
        allowed = fields.get("Allowed final claim", "")
        gap = fields.get("Evidence gap", "")
        intended = fields.get("Intended claim", "")
        if not has_real_contract_content(evidence):
            errors.append("active execution plan is marked complete/passing but Completion Claim Contract Evidence collected has no real evidence")
        if not has_real_contract_content(allowed):
            errors.append("active execution plan is marked complete/passing but Completion Claim Contract Allowed final claim has no real content")
        if has_real_contract_content(gap, allow_none=True) and not is_none_gap(gap):
            if not allowed_claim_is_narrower(intended, allowed):
                errors.append("active execution plan Completion Claim Contract Evidence gap is open, so Allowed final claim must be explicitly narrower than Intended claim")
    return errors


def has_real_evidence(value) -> bool:
    if isinstance(value, list):
        return any(has_real_evidence(item) for item in value)
    if isinstance(value, dict):
        return any(has_real_evidence(item) for item in value.values())
    if value is None:
        return False
    text = str(value).strip()
    if not text:
        return False
    return not (text.startswith("[") and text.endswith("]"))


def doc_stub_score(path: Path) -> int:
    if not path.exists():
        return 0
    text = path.read_text()
    return len(PLACEHOLDER_BRACKET_RE.findall(text)) + len(PLACEHOLDER_DATE_RE.findall(text))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", action="store_true", help="apply release-time state checks")
    args = parser.parse_args()

    root = Path(os.environ.get("HARNESS_ROOT") or Path.cwd()).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    feature_path = root / "feature_list.json"
    data = load_json(feature_path, errors)
    features = data.get("features", []) if isinstance(data, dict) else []
    if data and not isinstance(features, list):
        errors.append("feature_list.json: features must be a list")
        features = []

    feature_by_id = {}
    in_progress = []
    for feature in features:
        if not isinstance(feature, dict):
            errors.append("feature_list.json: every feature must be an object")
            continue
        fid = feature.get("id")
        if fid:
            feature_by_id[fid] = feature
        status = feature.get("status")
        if status == "in_progress":
            in_progress.append(fid or "[missing id]")
        if status == "passing" and not has_real_evidence(feature.get("evidence")):
            errors.append(f"feature_list.json: passing feature {fid or '[missing id]'} has no evidence")
    if len(in_progress) > 1:
        errors.append("feature_list.json: more than one in_progress feature: " + ", ".join(in_progress))

    active_id = data.get("active_feature_id") if isinstance(data, dict) else None
    if active_id and active_id not in feature_by_id:
        warnings.append(f"feature_list.json: active_feature_id {active_id!r} does not match any feature id")

    feature_text = feature_path.read_text() if feature_path.exists() else ""
    if any(pattern in feature_text for pattern in PLACEHOLDER_PATTERNS[:2]):
        warnings.append("feature_list.json still contains starter placeholders")

    plan_path = root / "docs/agent/exec-plans/active/current.md"
    plan: dict[str, str] = {}
    plan_is_template = True
    if not plan_path.exists():
        errors.append("missing docs/agent/exec-plans/active/current.md")
    else:
        plan = parse_plan(plan_path)
        plan_text = plan.get("text", "")
        plan_is_template = any(pattern in plan_text for pattern in PLACEHOLDER_PATTERNS[2:])
        if plan_is_template:
            warnings.append("active execution plan still contains starter placeholders")
        missing_sections = [section for section in REQUIRED_PLAN_SECTIONS if not re.search(rf"^## {re.escape(section)}\s*$", plan_text, re.MULTILINE)]
        for section in missing_sections:
            message = f"active execution plan missing required section: {section}"
            if args.release:
                errors.append(message)
            else:
                warnings.append(message)
        slice_match = re.search(r"^## Slice validation\s*(.*?)(?:\n## |\Z)", plan_text, re.MULTILINE | re.DOTALL)
        slice_text = slice_match.group(1) if slice_match else ""
        if re.search(r"^Status:\s*blocked\b", slice_text, re.MULTILINE | re.IGNORECASE):
            errors.append("active execution plan slice validation is BLOCKED")
        elif re.search(r"^Status:\s*needs_refinement\b", slice_text, re.MULTILINE | re.IGNORECASE):
            warnings.append("active execution plan slice validation still needs refinement")
        if args.release and not plan_is_template:
            errors.extend(routing_contract_errors(plan_text))
            errors.extend(completion_claim_contract_errors(plan_text, plan.get("plan_status", "")))

    plan_feature = plan.get("feature_id") if plan else None
    if active_id and plan_feature and plan_feature not in {"not tracked", "none", "n/a"} and active_id != plan_feature:
        warnings.append(f"active_feature_id {active_id!r} does not match active plan Feature ID {plan_feature!r}")

    for rel in DOC_STUB_TARGETS:
        path = root / rel
        score = doc_stub_score(path)
        if score >= 3:
            message = f"{rel} still looks stubbed ({score} bracketed placeholders/YYYY-MM-DD literals)"
            if args.release and not plan_is_template:
                errors.append(message)
            else:
                warnings.append(message)

    eval_path = root / "docs/agent/EVALUATION_CHECKLIST.md"
    if eval_path.exists():
        eval_text = eval_path.read_text()
        verdict_block = re.search(r"^Verdict:\s*block\s*$", eval_text, re.MULTILINE | re.IGNORECASE)
        verdict_revise = re.search(r"^Verdict:\s*revise\s*$", eval_text, re.MULTILINE | re.IGNORECASE)
        verdict_pass = re.search(r"^Verdict:\s*pass\s*$", eval_text, re.MULTILINE | re.IGNORECASE)
        verdict_template = re.search(r"^Verdict:\s*pass\s*\|\s*revise\s*\|\s*block\s*$", eval_text, re.MULTILINE)
        if verdict_block or verdict_revise:
            verdict = "block" if verdict_block else "revise"
            message = f"EVALUATION_CHECKLIST.md verdict is {verdict}"
            if args.release and not plan_is_template:
                errors.append(message)
            else:
                warnings.append(message)
        elif args.release and not plan_is_template and not verdict_pass and verdict_template:
            warnings.append("EVALUATION_CHECKLIST.md still has the template verdict line; fill in pass/revise/block before release if used")

    if args.release:
        status = (plan.get("plan_status") or "").lower()
        evidence = plan.get("evidence_log", "")
        if status in {"passing", "complete", "done", "ready"} and not has_real_evidence(evidence):
            errors.append("active execution plan is marked complete/passing but Evidence log has no real evidence")

    for warning in warnings:
        print(f"WARN: {warning}")
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: harness state check complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
