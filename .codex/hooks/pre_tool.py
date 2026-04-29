#!/usr/bin/env python3
"""PreToolUse policy for the solo-builder Codex harness."""
from __future__ import annotations
import json, re, sys
from typing import Any

def block(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))

def warn(message: str) -> None:
    print(json.dumps({"systemMessage": message}))

def stringify(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, sort_keys=True, default=str)

def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {})
    command = stringify(tool_input.get("command", tool_input))
    text = re.sub(r"\s+", " ", command.strip()).lower()
    destructive = [
        (r"\bgit\s+reset\s+--hard\b", "Blocked destructive git reset. Use a reversible plan or ask the user explicitly."),
        (r"\bgit\s+clean\s+-[^\n]*[fd]", "Blocked destructive git clean. This can delete untracked work."),
        (r"\bgit\s+push\b[^\n]*(--force|-f|--force-with-lease)", "Blocked force push. Ask the user explicitly before rewriting remote history."),
        (r"\bgit\s+branch\s+-d\b|\bgit\s+branch\s+-D\b", "Blocked branch deletion. Ask the user explicitly before deleting branches."),
        (r"\brm\s+-rf\s+(/|~|\$home|\.\.|\*)", "Blocked broad rm -rf pattern. Narrow the target and explain why."),
    ]
    for pattern, reason in destructive:
        if re.search(pattern, text):
            block(reason)
            return 0
    production = [
        (r"\bvercel\s+deploy\b[^\n]*--prod\b", "Blocked production Vercel deploy. Use preview deploy unless production was explicitly requested."),
        (r"\bfirebase\s+deploy\b", "Blocked Firebase deploy. Ask before production-impacting deploys."),
        (r"\bsupabase\s+db\s+(reset|push|migrate)\b", "Blocked Supabase database mutation. Ask before migrations or destructive database changes."),
        (r"\b(prisma|drizzle)\b[^\n]*\b(migrate\s+deploy|db\s+push)\b", "Blocked production-like database migration command. Ask before schema/data changes."),
        (r"\bkubectl\s+(delete|apply|replace|patch|scale)\b", "Blocked Kubernetes mutation. Ask before infrastructure changes."),
    ]
    for pattern, reason in production:
        if re.search(pattern, text):
            block(reason)
            return 0
    risky = [r"\.env(\.|\b)", r"secret", r"credential", r"private[_-]?key", r"auth/|/auth|session|payment|stripe|migration|migrations/"]
    if tool_name in {"Bash", "apply_patch", "Edit", "Write"} and any(re.search(pattern, text) for pattern in risky):
        warn("High-risk path or keyword detected (secrets/auth/payments/migrations). Proceed only if explicitly in scope and run security-reviewer before shipping.")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
