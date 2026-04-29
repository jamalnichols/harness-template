#!/usr/bin/env python3
"""PostToolUse review hook for capturing failures and risky edit signals."""
from __future__ import annotations
import json, re, subprocess, sys
from datetime import datetime
from pathlib import Path
from typing import Any

def stringify(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, sort_keys=True, default=str)

def append_failure(cwd: Path, title: str, details: str) -> None:
    path = cwd / "docs/agent/FAILURE_LOG.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"\n## {stamp} — {title}\n\n{details.strip()[:4000]}\n")


def append_demotion(cwd: Path, title: str) -> None:
    path = cwd / "docs/agent/QUALITY_EVIDENCE.md"
    if not path.exists():
        return
    stamp = datetime.now().strftime("%Y-%m-%d")
    with path.open("a", encoding="utf-8") as handle:
        handle.write(
            f"\n### {stamp} auto-demotion\n\n"
            f"- Trigger: gate failure recorded in FAILURE_LOG.md ({title[:200]})\n"
            f"- Action required: investigate root cause before promoting affected domain or layer back\n"
        )

def changed_count(cwd: Path) -> int | None:
    try:
        result = subprocess.run(["git", "status", "--short"], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=5)
    except Exception:
        return None
    if result.returncode != 0:
        return None
    return len([line for line in result.stdout.splitlines() if line.strip()])

def context(message: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}))

def looks_like_gate_command(command: str) -> bool:
    """Return true only for commands that execute a verification gate.

    This avoids false positives when Codex merely reads docs or source files
    whose paths contain words like "test", "doctor", or "FAILURE_LOG".
    """
    prefix = r"(^|[;&|]\s*)(?:[A-Za-z_][A-Za-z0-9_]*=(?:\"[^\"]*\"|'[^']*'|\S+)\s+)*"
    gate_patterns = (
        prefix + r"(?:(?:bash|sh)\s+)?(?:\./)?(?:harness-template/)?scripts/agent/(?:doctor|preflight|security-gate|test-gate|release-check)\.sh\b",
        prefix + r"(?:npm|pnpm|yarn|bun)\s+(?:(?:run)\s+)?(?:test|lint|build|typecheck)\b",
        prefix + r"(?:pytest|vitest|playwright|xcodebuild|gradle)\b",
        prefix + r"cargo\s+test\b",
        prefix + r"go\s+test\b",
    )
    return any(re.search(pattern, command) for pattern in gate_patterns)

def strip_summary_noise(response: str) -> str:
    """Remove known diagnostic summaries that may quote historical failures.

    PostToolUse receives the full output of compound commands. A successful gate
    followed by `telemetry-summary.py` can legitimately print a "Failed commands"
    section about an earlier red test. That text is not evidence that the current
    gate failed, so do not let it trigger FAILURE_LOG writes.
    """
    lowered = response.lower()
    marker = "codex telemetry summary"
    index = lowered.find(marker)
    if index >= 0:
        return response[:index]
    return response


def has_failure_signal(response: str) -> bool:
    response = strip_summary_noise(response).lower()
    failure_signal = r"""
        (^|\n)\s*(fail|failed|error):\s
        | \b(failing|exception|traceback|command\ not\ found)\b
        | (exit\ code|exit\ status|returncode)[^\n]*(1|2|127|130)
    """
    return bool(re.search(failure_signal, response, re.VERBOSE))

def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    cwd = Path(payload.get("cwd") or ".").resolve()
    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {})
    tool_response = payload.get("tool_response", {})
    command = stringify(tool_input.get("command", tool_input))
    response = stringify(tool_response)
    command_lower = command.lower()
    response_lower = response.lower()
    if looks_like_gate_command(command_lower) and has_failure_signal(response_lower):
        title = f"Possible failed {tool_name or 'tool'} gate"
        append_failure(cwd, title, f"Command/input:\n```\n{command[:2000]}\n```\n\nResponse excerpt:\n```\n{response[:2000]}\n```")
        append_demotion(cwd, title)
        context("A possible failing gate was recorded in docs/agent/FAILURE_LOG.md and a demotion row was added to docs/agent/QUALITY_EVIDENCE.md. Resolve or explain it before shipping.")
        return 0
    count = changed_count(cwd)
    if count is not None and count >= 25:
        context(f"Large working-tree change detected ({count} changed files). Confirm this is intentional before continuing.")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
