#!/usr/bin/env python3
"""Summarize local Codex hook telemetry captured by the LangSmith bridge.

The LangSmith hook writes redacted JSONL events under ~/.codex/langsmith-spool.
This command turns that raw event stream into a compact operational summary for
humans and agents: prompts, tools, failed commands, verification commands,
changed files, completion signals, hook latency, and final status.

It is intentionally read-only, dependency-free, and local-first. It does not
upload telemetry or require a LangSmith API key.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

DEFAULT_SPOOL_DIR = Path.home() / ".codex" / "langsmith-spool"
DEFAULT_MAX_ITEMS = 8
DEFAULT_MAX_TEXT = 220

PROCESS_EXIT_PATTERN = re.compile(r"\bProcess exited with code\s+([1-9][0-9]*)\b", re.IGNORECASE)
LEADING_FAILURE_PATTERNS = (
    re.compile(r"^Exited with status\s+([1-9][0-9]*)\b", re.IGNORECASE),
    re.compile(r"^exit status\s+([1-9][0-9]*)\b", re.IGNORECASE),
    re.compile(r"^returned non-zero exit status\s+([1-9][0-9]*)\b", re.IGNORECASE),
    re.compile(r"^Traceback \(most recent call last\)", re.IGNORECASE),
    re.compile(r"^AssertionError\b"),
    re.compile(r"^FAILED \(", re.MULTILINE),
)

VERIFICATION_PATTERNS = (
    "scripts/agent/start-session.sh",
    "scripts/agent/preflight.sh",
    "scripts/agent/test-gate.sh",
    "scripts/agent/security-gate.sh",
    "scripts/agent/release-check.sh",
    "git diff --check",
    "git diff --cached --check",
    "pytest",
    "npm test",
    "npm run test",
    "pnpm test",
    "yarn test",
    "bun test",
    "go test",
    "cargo test",
)

COMPLETION_SIGNAL_PHRASES = {
    "changed files": ("changed files", "files changed"),
    "tests/commands": ("tests/commands run", "commands run", "tests run", "commands/tests"),
    "verification result": ("verification result", "validation passed", "verification passed", "verified with"),
    "caveats": ("unresolved risks", "risks/caveats", "caveats", "known caveats"),
    "progress update": ("progress.md", "progress update", "progress notes"),
    "active plan/feature state": ("active plan", "feature state", "plan/feature state"),
}

SECTION_HEADERS = (
    "changed files",
    "tests/commands",
    "tests run",
    "commands run",
    "verification",
    "verification result",
    "unresolved risks",
    "risks/caveats",
    "caveats",
    "progress.md",
    "progress update",
    "active plan",
    "feature state",
    "confidence",
    "key learnings",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize local Codex LangSmith-hook telemetry.")
    parser.add_argument("--spool-dir", type=Path, default=DEFAULT_SPOOL_DIR, help="Directory containing telemetry JSONL spool files. Default: ~/.codex/langsmith-spool")
    parser.add_argument("--session", help="Summarize a specific Codex session_id.")
    parser.add_argument("--cwd", default=os.getcwd(), help="Filter sessions by working directory. Default: current directory.")
    parser.add_argument("--latest", action="store_true", help="Summarize the latest matching session. This is the default.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of text.")
    parser.add_argument("--max-items", type=int, default=DEFAULT_MAX_ITEMS, help="Maximum list items to print per section.")
    parser.add_argument("--no-cwd-filter", action="store_true", help="Ignore cwd and pick the latest session across all spool files unless --session is set.")
    return parser.parse_args()


def parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def truncate(text: Any, max_chars: int = DEFAULT_MAX_TEXT) -> str:
    value = " ".join(str(text or "").split())
    if len(value) <= max_chars:
        return value
    return value[: max_chars - 1].rstrip() + "…"


def payload_of(event: dict[str, Any]) -> dict[str, Any]:
    payload = event.get("payload")
    return payload if isinstance(payload, dict) else {}


def metadata_of(event: dict[str, Any]) -> dict[str, Any]:
    metadata = event.get("metadata")
    return metadata if isinstance(metadata, dict) else {}


def event_name(event: dict[str, Any]) -> str:
    return str(event.get("hook_event_name") or payload_of(event).get("hook_event_name") or "")


def event_session(event: dict[str, Any]) -> str:
    return str(event.get("session_id") or payload_of(event).get("session_id") or metadata_of(event).get("codex_session_id") or "")


def event_turn(event: dict[str, Any]) -> str:
    return str(event.get("turn_id") or payload_of(event).get("turn_id") or metadata_of(event).get("codex_turn_id") or "")


def event_cwd(event: dict[str, Any]) -> str:
    return str(payload_of(event).get("cwd") or metadata_of(event).get("cwd") or "")


def event_tool(event: dict[str, Any]) -> str:
    return str(event.get("tool_name") or payload_of(event).get("tool_name") or metadata_of(event).get("tool_name") or "")


def event_tool_use_id(event: dict[str, Any]) -> str:
    return str(event.get("tool_use_id") or payload_of(event).get("tool_use_id") or metadata_of(event).get("codex_tool_use_id") or "")


def command_from_event(event: dict[str, Any]) -> str:
    tool_input = payload_of(event).get("tool_input")
    if isinstance(tool_input, dict):
        for key in ("command", "cmd", "chars"):
            value = tool_input.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
    return ""


def response_from_event(event: dict[str, Any]) -> Any:
    payload = payload_of(event)
    for key in ("tool_response", "response", "tool_output", "output"):
        if key in payload:
            return payload[key]
    return ""


def read_events(spool_dir: Path) -> list[dict[str, Any]]:
    if not spool_dir.exists() or not spool_dir.is_dir():
        raise FileNotFoundError(f"No telemetry spool files found in {spool_dir}")
    files = sorted(spool_dir.glob("*.jsonl"))
    if not files:
        raise FileNotFoundError(f"No telemetry spool files found in {spool_dir}")
    events: list[dict[str, Any]] = []
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line_number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(record, dict):
                record.setdefault("_spool_file", str(path))
                record.setdefault("_line_number", line_number)
                events.append(record)
    if not events:
        raise FileNotFoundError(f"No readable telemetry events found in {spool_dir}")
    return events


def select_session(events: list[dict[str, Any]], session_id: str | None, cwd: str | None) -> tuple[str, list[dict[str, Any]]]:
    filtered = events
    if session_id:
        filtered = [event for event in filtered if event_session(event) == session_id]
    elif cwd:
        filtered = [event for event in filtered if event_cwd(event) == cwd]
    if not filtered:
        target = f"session {session_id}" if session_id else f"cwd {cwd}"
        raise LookupError(f"No telemetry events found for {target}")

    by_session: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in filtered:
        sid = event_session(event)
        if sid:
            by_session[sid].append(event)
    if not by_session:
        raise LookupError("No telemetry events with session_id found")

    def latest_timestamp(rows: list[dict[str, Any]]) -> datetime:
        times = [parse_time(row.get("captured_at")) for row in rows]
        real_times = [time for time in times if time is not None]
        return max(real_times) if real_times else datetime.min

    selected = max(by_session, key=lambda sid: latest_timestamp(by_session[sid]))
    rows = sorted(by_session[selected], key=lambda row: parse_time(row.get("captured_at")) or datetime.min)
    return selected, rows


def is_failure_response(response: Any) -> tuple[bool, str]:
    if isinstance(response, dict):
        for key in ("exit_code", "returncode", "status"):
            value = response.get(key)
            if isinstance(value, int) and value != 0:
                return True, f"tool exited with {value}"
            if isinstance(value, str) and value.lower() in {"error", "failed", "failure"}:
                return True, f"tool status: {value}"
        stderr = response.get("stderr")
        if isinstance(stderr, str):
            failed, reason = failure_from_text(stderr)
            if failed:
                return True, reason
        return False, ""
    return failure_from_text(str(response or ""))


def failure_from_text(text: str) -> tuple[bool, str]:
    # Codex tool output can include arbitrary file contents. Be conservative:
    # only treat explicit process-exit markers anywhere as failures; traceback
    # and test-failure text count only when they lead the tool response.
    process_match = PROCESS_EXIT_PATTERN.search(text)
    if process_match:
        return True, truncate(process_match.group(0), 160)
    leading = text.lstrip()
    for pattern in LEADING_FAILURE_PATTERNS:
        match = pattern.search(leading)
        if match:
            return True, truncate(match.group(0), 160)
    return False, ""


def is_verification_command(command: str) -> bool:
    return verification_segment(command) is not None


def verification_segment(command: str) -> str | None:
    # Avoid treating file-inspection commands like `sed ... release-check.sh` as
    # verification. A verification command must be the leading executable in at
    # least one shell segment.
    for segment in shell_segments(command):
        lowered = segment.lower()
        if any(lowered.startswith(pattern) for pattern in VERIFICATION_PATTERNS):
            return segment
        if re.match(r"^python3?\s+tests/", lowered):
            return segment
    return None


def shell_segments(command: str) -> list[str]:
    segments: list[str] = []
    heredoc_end: str | None = None
    heredoc_re = re.compile(r"<<[-]?['\"]?([A-Za-z0-9_]+)['\"]?")

    for raw_line in command.splitlines():
        stripped = raw_line.strip()
        if heredoc_end:
            if stripped == heredoc_end:
                heredoc_end = None
            continue

        match = heredoc_re.search(raw_line)
        line_to_split = raw_line
        if match:
            heredoc_end = match.group(1)
            line_to_split = raw_line[: match.end()]

        normalized = line_to_split.replace("&&", "\n").replace("||", "\n").replace(";", "\n")
        for raw in normalized.splitlines():
            segment = " ".join(raw.strip().split())
            if not segment or segment.startswith("#"):
                continue
            # Drop common shell setup prefixes when they stand alone.
            if segment.startswith("set ") or segment.startswith("export "):
                continue
            segments.append(segment)
    return segments


def extract_last_message(events: list[dict[str, Any]]) -> str:
    for event in reversed(events):
        if event_name(event) == "Stop":
            value = payload_of(event).get("last_assistant_message")
            if isinstance(value, str):
                return value
    return ""


def extract_changed_files(message: str, cwd: str) -> list[str]:
    found: list[str] = []
    lines = message.splitlines()
    for index, line in enumerate(lines):
        lowered = line.lower().strip("# -*")
        if lowered.startswith("changed files") or lowered.startswith("files changed"):
            after = line.split(":", 1)[1] if ":" in line else ""
            found.extend(split_file_candidates(after))
            for next_line in lines[index + 1 :]:
                stripped = next_line.strip()
                if not stripped:
                    break
                normalized = stripped.lower().strip("# -*")
                if any(normalized.startswith(header) for header in SECTION_HEADERS):
                    break
                found.extend(split_file_candidates(stripped))
            break

    if cwd and Path(cwd).exists():
        found.extend(current_git_status_files(cwd))

    return unique_preserve_order([item for item in found if item])[:DEFAULT_MAX_ITEMS]


def split_file_candidates(text: str) -> list[str]:
    cleaned = text.replace("`", "")
    pieces: list[str] = []
    for raw in re.split(r"[,;]", cleaned):
        item = raw.strip().lstrip("-•* ").strip()
        if not item:
            continue
        # Keep likely paths. This intentionally accepts dotted root files like README.md.
        if "/" in item or re.search(r"\.[A-Za-z0-9]{1,8}$", item):
            pieces.append(item)
    return pieces


def current_git_status_files(cwd: str) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "status", "--short"],
            cwd=cwd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=2,
            check=False,
        )
    except Exception:
        return []
    if result.returncode != 0:
        return []
    files = []
    for line in result.stdout.splitlines():
        if len(line) > 3:
            files.append(line[3:].strip())
    return files


def unique_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        if value not in seen:
            output.append(value)
            seen.add(value)
    return output


def unique_dicts_by_command(values: list[dict[str, str]]) -> list[dict[str, str]]:
    seen: set[str] = set()
    output: list[dict[str, str]] = []
    for value in values:
        command = value.get("command", "")
        if command not in seen:
            output.append(value)
            seen.add(command)
    return output


def completion_signals(message: str) -> dict[str, str]:
    lower = message.lower()
    return {
        signal: "present" if any(phrase in lower for phrase in phrases) else "missing"
        for signal, phrases in COMPLETION_SIGNAL_PHRASES.items()
    }


def latency_stats(events: list[dict[str, Any]]) -> dict[str, float | int | None]:
    values = [event.get("hook_duration_ms_before_upload") for event in events]
    samples = [float(value) for value in values if isinstance(value, (int, float))]
    if not samples:
        return {"count": 0, "avg_ms": None, "p95_ms": None, "max_ms": None}
    ordered = sorted(samples)
    index = max(0, min(len(ordered) - 1, math.ceil(len(ordered) * 0.95) - 1))
    return {
        "count": len(samples),
        "avg_ms": round(sum(samples) / len(samples), 1),
        "p95_ms": round(ordered[index], 1),
        "max_ms": round(max(samples), 1),
    }


def summarize(events: list[dict[str, Any]], session_id: str) -> dict[str, Any]:
    cwd = next((event_cwd(event) for event in events if event_cwd(event)), "")
    times = [parse_time(event.get("captured_at")) for event in events]
    real_times = [time for time in times if time is not None]
    started_at = min(real_times).isoformat() if real_times else None
    ended_at = max(real_times).isoformat() if real_times else None
    duration_seconds = int((max(real_times) - min(real_times)).total_seconds()) if len(real_times) >= 2 else 0

    prompts = [truncate(payload_of(event).get("prompt"), 300) for event in events if event_name(event) == "UserPromptSubmit" and payload_of(event).get("prompt")]

    pre_by_id: dict[str, dict[str, Any]] = {}
    tool_counts: Counter[str] = Counter()
    commands: list[str] = []
    for event in events:
        if event_name(event) != "PreToolUse":
            continue
        tool = event_tool(event) or "unknown"
        tool_counts[tool] += 1
        tool_use_id = event_tool_use_id(event)
        if tool_use_id:
            pre_by_id[tool_use_id] = event
        command = command_from_event(event)
        if command:
            commands.append(command)

    failed_commands: list[dict[str, str]] = []
    verification: list[dict[str, str]] = []
    for event in events:
        if event_name(event) != "PostToolUse":
            continue
        tool_use_id = event_tool_use_id(event)
        pre_event = pre_by_id.get(tool_use_id, {})
        command = command_from_event(event) or command_from_event(pre_event)
        failed, reason = is_failure_response(response_from_event(event))
        if failed:
            failed_commands.append({"command": truncate(command or event_tool(event) or "unknown", 300), "reason": reason})
        verification_cmd = verification_segment(command) if command else None
        if verification_cmd and not failed:
            verification.append({"command": truncate(verification_cmd, 300), "status": "pass"})

    last_message = extract_last_message(events)
    signals = completion_signals(last_message)
    missing_signals = [name for name, status in signals.items() if status == "missing"]
    changed_files = extract_changed_files(last_message, cwd)

    if failed_commands:
        final_status = f"needs review: {len(failed_commands)} failed command(s) detected"
    elif missing_signals:
        final_status = "incomplete: missing " + ", ".join(missing_signals)
    else:
        final_status = "clean: no failed commands detected and completion signals present"

    verification = unique_dicts_by_command(verification)
    failed_commands = unique_dicts_by_command(failed_commands)

    return {
        "session_id": session_id,
        "cwd": cwd,
        "started_at": started_at,
        "ended_at": ended_at,
        "duration_seconds": duration_seconds,
        "event_count": len(events),
        "event_counts": dict(Counter(event_name(event) for event in events)),
        "prompts": prompts,
        "tool_counts": dict(tool_counts),
        "important_commands": [truncate(command, 300) for command in unique_preserve_order(commands)[:DEFAULT_MAX_ITEMS]],
        "failed_commands": failed_commands[:DEFAULT_MAX_ITEMS],
        "verification": verification[:DEFAULT_MAX_ITEMS],
        "changed_files": changed_files,
        "completion_signals": signals,
        "hook_latency": latency_stats(events),
        "final_status": final_status,
    }


def format_duration(seconds: int) -> str:
    minutes, secs = divmod(max(0, seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m {secs}s"
    if minutes:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def print_list(title: str, values: list[Any], max_items: int) -> list[str]:
    lines = [title]
    if not values:
        return lines + ["- none detected"]
    for item in values[:max_items]:
        if isinstance(item, dict):
            if "reason" in item:
                lines.append(f"- {item.get('command')} — {item.get('reason')}")
            elif "status" in item:
                lines.append(f"- {item.get('status', 'unknown').upper()}: {item.get('command')}")
            else:
                lines.append(f"- {json.dumps(item, sort_keys=True)}")
        else:
            lines.append(f"- {item}")
    if len(values) > max_items:
        lines.append(f"- … {len(values) - max_items} more")
    return lines


def render_text(summary: dict[str, Any], max_items: int) -> str:
    lines: list[str] = []
    lines.append("Codex telemetry summary")
    lines.append(f"Session: {summary['session_id']}")
    lines.append(f"Repo: {summary.get('cwd') or 'unknown'}")
    lines.append(f"Events: {summary['event_count']}")
    lines.append(f"Duration: {format_duration(int(summary.get('duration_seconds') or 0))}")
    lines.append("")
    lines.extend(print_list("User prompts", summary["prompts"], max_items))
    lines.append("")
    lines.append("Commands/tools run")
    if summary["tool_counts"]:
        for tool, count in sorted(summary["tool_counts"].items(), key=lambda item: (-item[1], item[0])):
            lines.append(f"- {tool}: {count}")
    else:
        lines.append("- none detected")
    lines.append("")
    lines.extend(print_list("Important commands", summary["important_commands"], max_items))
    lines.append("")
    lines.extend(print_list("Failed commands", summary["failed_commands"], max_items))
    lines.append("")
    lines.extend(print_list("Verification", summary["verification"], max_items))
    lines.append("")
    lines.extend(print_list("Files changed", summary["changed_files"], max_items))
    lines.append("")
    lines.append("Completion signals")
    for signal, status in summary["completion_signals"].items():
        lines.append(f"- {signal}: {status}")
    lines.append("")
    latency = summary["hook_latency"]
    lines.append("Hook latency")
    if latency["count"]:
        lines.append(f"- avg: {latency['avg_ms']}ms")
        lines.append(f"- p95: {latency['p95_ms']}ms")
        lines.append(f"- max: {latency['max_ms']}ms")
    else:
        lines.append("- none detected")
    lines.append("")
    lines.append("Final status")
    lines.append(f"{summary['final_status']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    args = parse_args()
    try:
        events = read_events(args.spool_dir)
        cwd_filter = None if args.no_cwd_filter or args.session else args.cwd
        session_id, selected = select_session(events, args.session, cwd_filter)
        summary = summarize(selected, session_id)
    except (FileNotFoundError, LookupError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print(render_text(summary, args.max_items), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
