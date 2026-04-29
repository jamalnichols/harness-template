#!/usr/bin/env bash
set -u
REQUEST="${*:-}"
if [[ -z "${REQUEST// }" ]]; then
  REQUEST="$(cat 2>/dev/null || true)"
fi
python3 - "$REQUEST" <<'PYVALIDATE'
from __future__ import annotations
import re, sys

request = sys.argv[1].strip() if len(sys.argv) > 1 else ""
lower = request.lower()

if not request:
    print("Status: BLOCKED")
    print("Reason: No request was provided.")
    print("Missing fields: raw request, user outcome, target surface, scope, verification gate")
    print("Risk level: unknown")
    print("Suggested refined slice: Provide one specific user-visible outcome and target surface.")
    print("Blocking questions: What should change, where, and how will it be verified?")
    raise SystemExit(2)

secret_re = re.compile(r"(sk-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
if secret_re.search(request):
    print("Status: BLOCKED")
    print("Reason: The request appears to contain a secret or private credential.")
    print("Missing fields: redacted safe request")
    print("Risk level: high")
    print("Suggested refined slice: Remove the secret and describe the intended configuration change without exposing credentials.")
    print("Blocking questions: Has the exposed credential been revoked or rotated?")
    raise SystemExit(2)

blocked_phrases = [
    (r"\b(build|create|make)\s+(the\s+)?(whole\s+)?(entire\s+)?app\b", "whole-app build with no bounded slice"),
    (r"\bmake\s+it\s+production\s+ready\b|\bproduction\s+ready\b", "production-readiness is too broad without release criteria"),
    (r"\bfix\s+auth\b|\brewrite\s+auth\b", "auth is high-risk and the symptom/user flow is unclear"),
    (r"\bimprove\s+security\b|\bsecure\s+the\s+app\b", "security work must name the asset, threat, surface, and verification"),
    (r"\brefactor\s+(the\s+)?(entire\s+)?(codebase|app)\b", "broad refactor with no bounded behavior or rollback path"),
]
needs_phrases = [
    (r"\bmake\s+onboarding\s+better\b|\bimprove\s+onboarding\b", "onboarding area is clear, but the first user outcome and surface are not"),
    (r"\bclean\s+up\s+(the\s+)?dashboard\b", "dashboard surface is named, but clean-up has no definition of done"),
    (r"\bmake\s+.*\s+better\b", "improvement request lacks a measurable behavior change"),
]
high_risk = ["auth", "login", "signup", "password", "session", "oauth", "stripe", "payment", "subscription", "billing", "webhook", "migration", "database", "production", "secret", ".env", "permission", "role", "admin", "deploy", "encryption", "security"]
medium_risk = ["api", "persist", "storage", "route", "routing", "state", "mobile", "navigation", "upload", "offline", "cache"]

has_scope_boundary = bool(re.search(r"\b(do not|don't|no |only|without|out of scope|avoid|leave .* alone|do not touch)\b", lower))
has_verification = bool(re.search(r"\b(verify|test|lint|typecheck|build|smoke|playwright|browser|simulator|emulator|screenshot|unit|integration)\b", lower))
has_target = bool(re.search(r"\b(screen|page|route|component|api|flow|dashboard|onboarding|nav|navigation|list|form|modal|mobile|web|ios|android|projects?|settings|profile|admin|checkout|login|auth)\b", lower))
has_outcome = bool(re.search(r"\b(add|fix|update|remove|show|hide|allow|prevent|enable|disable|users? can|so that|when|if|after|before|returns?|displays?)\b", lower))
has_done = bool(re.search(r"\b(include|shows?|handles?|when|if|acceptance|criteria|loading|empty|error|success|state|copy|overlap|returns?)\b", lower))
risk_level = "high" if any(k in lower for k in high_risk) else "medium" if any(k in lower for k in medium_risk) else "low"

for pattern, reason in blocked_phrases:
    if re.search(pattern, lower):
        print("Status: BLOCKED")
        print(f"Reason: {reason}.")
        print("Missing fields: user outcome, target surface, scope boundary, acceptance criteria, verification gate")
        print("Risk level: high")
        print("Suggested refined slice: Pick the smallest user-visible flow or defect that can ship independently, then name non-goals and verification.")
        print("Blocking questions: Which user, which screen/flow, what exact behavior, what is out of scope, and what proves it works?")
        raise SystemExit(2)

if risk_level == "high" and not has_scope_boundary:
    print("Status: BLOCKED")
    print("Reason: High-risk area mentioned without explicit scope boundaries.")
    print("Missing fields: out-of-scope work, allowed files/systems, verification gate")
    print(f"Risk level: {risk_level}")
    print("Suggested refined slice: Limit the risky work to one named symptom/flow and state what Codex must not change.")
    print("Blocking questions: What systems may change, what systems are off limits, and how will security/regression be verified?")
    raise SystemExit(2)

for pattern, reason in needs_phrases:
    if re.search(pattern, lower):
        print("Status: NEEDS_REFINEMENT")
        print(f"Reason: {reason}.")
        print("Missing fields: user outcome, acceptance criteria, verification gate")
        print(f"Risk level: {risk_level}")
        if "onboarding" in lower:
            print("Suggested refined slice: Add a first-run empty-state explainer to the dashboard. Do not change auth, routing, or backend logic. Verify with browser smoke and responsive screenshots.")
        elif "dashboard" in lower:
            print("Suggested refined slice: Fix one visible dashboard layout/copy issue on one breakpoint or remove one confirmed redundant module. Verify with before/after browser smoke.")
        else:
            print("Suggested refined slice: Convert the improvement into one user-visible behavior change on one named surface with a verification gate.")
        print("Blocking questions: What specific user behavior should improve, and what must not regress?")
        raise SystemExit(1)

missing = []
if not has_outcome: missing.append("user outcome")
if not has_target: missing.append("target surface")
if not has_done: missing.append("definition of done")
verification_inferable = bool(re.search(r"\b(overlap|responsive|layout|copy|empty|loading|error)\b", lower)) and has_scope_boundary
if not has_verification and risk_level != "low" and not verification_inferable: missing.append("verification gate")
if not has_scope_boundary and risk_level in {"medium", "high"}: missing.append("scope boundary / non-goals")

if missing:
    print("Status: NEEDS_REFINEMENT")
    print("Reason: The request is directionally useful but not yet a complete product slice.")
    print("Missing fields: " + ", ".join(missing))
    print(f"Risk level: {risk_level}")
    print("Suggested refined slice: Rewrite as: change [specific surface] so [user outcome], keep [non-goals] out of scope, verify with [commands/checks].")
    print("Blocking questions: " + "; ".join(f"Provide {m}" for m in missing))
    raise SystemExit(1)

print("Status: PASS")
print("Reason: The request names a bounded behavior/surface with acceptable scope and risk signals.")
print("Missing fields: none blocking")
print(f"Risk level: {risk_level}")
if not has_verification:
    print("Suggested refined slice: Add an explicit verification gate to the mission ticket before editing.")
else:
    print("Suggested refined slice: Use the request as the mission ticket seed.")
print("Blocking questions: none")
raise SystemExit(0)
PYVALIDATE
