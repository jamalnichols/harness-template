#!/usr/bin/env python3
"""Fixture-based tests for scripts/agent/telemetry-summary.py."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "agent" / "telemetry-summary.py"


def event(name: str, session: str, turn: str, cwd: str, ts: str, **payload_overrides):
    hook_duration = payload_overrides.pop("hook_duration", 20.0)
    git_sha = payload_overrides.pop("git_sha", "abc1234")
    payload = {
        "hook_event_name": name,
        "session_id": session,
        "turn_id": turn,
        "cwd": cwd,
        "model": "gpt-5.5",
        "permission_mode": "bypassPermissions",
    }
    payload.update(payload_overrides)
    return {
        "captured_at": ts,
        "hook_duration_ms_before_upload": hook_duration,
        "hook_event_name": name,
        "metadata": {
            "codex_session_id": session,
            "codex_turn_id": turn,
            "cwd": cwd,
            "git_branch": "main",
            "git_sha": git_sha,
            "hook_event_name": name,
            "tool_name": payload.get("tool_name"),
        },
        "payload": payload,
        "session_id": session,
        "turn_id": turn,
        "tool_use_id": payload.get("tool_use_id"),
        "tool_name": payload.get("tool_name"),
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n")


class TelemetrySummaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.spool = Path(self.tmp.name)
        self.cwd = "/tmp/demo-repo"
        old_rows = [
            event("SessionStart", "old-session", "old-turn", self.cwd, "2026-04-29T10:00:00+00:00"),
            event("UserPromptSubmit", "old-session", "old-turn", self.cwd, "2026-04-29T10:00:01+00:00", prompt="older prompt"),
        ]
        rows = [
            event("SessionStart", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:00+00:00", hook_duration=12.0),
            event("UserPromptSubmit", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:01+00:00", prompt="Add the telemetry summary command"),
            event("PreToolUse", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:02+00:00", tool_name="Bash", tool_use_id="tool-1", tool_input={"command": "python3 tests/agent/test_telemetry_summary.py"}),
            event("PostToolUse", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:03+00:00", tool_name="Bash", tool_use_id="tool-1", tool_input={"command": "python3 tests/agent/test_telemetry_summary.py"}, tool_response="Process exited with code 1\nAssertionError: expected failure"),
            event("PreToolUse", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:04+00:00", tool_name="Bash", tool_use_id="tool-2", tool_input={"command": "scripts/agent/preflight.sh"}),
            event("PostToolUse", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:05+00:00", tool_name="Bash", tool_use_id="tool-2", tool_input={"command": "scripts/agent/preflight.sh"}, tool_response="PASS: harness state check complete\nPreflight complete."),
            event("PreToolUse", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:06+00:00", tool_name="mcp__engram__mem_save", tool_use_id="tool-3", tool_input={"title": "saved"}),
            event("PostToolUse", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:07+00:00", tool_name="mcp__engram__mem_save", tool_use_id="tool-3", tool_response="Memory saved"),
            event("Stop", "demo-session", "turn-1", self.cwd, "2026-04-29T12:00:08+00:00", last_assistant_message="Changed files: scripts/agent/telemetry-summary.py, tests/agent/test_telemetry_summary.py\nTests/commands run: python3 tests/agent/test_telemetry_summary.py; scripts/agent/preflight.sh\nVerification result: pass after red-green\nUnresolved risks/caveats: none\nPROGRESS.md status: updated\nActive plan/feature state: passing"),
        ]
        write_jsonl(self.spool / "2026-04-29-old-session.jsonl", old_rows)
        write_jsonl(self.spool / "2026-04-29-demo-session.jsonl", rows)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_summary(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--spool-dir", str(self.spool), *args],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def test_plain_summary_picks_latest_session_for_cwd_and_surfaces_operational_signals(self) -> None:
        result = self.run_summary("--cwd", self.cwd)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("Session: demo-session", out)
        self.assertIn("Add the telemetry summary command", out)
        self.assertIn("Bash: 2", out)
        self.assertIn("mcp__engram__mem_save: 1", out)
        self.assertIn("python3 tests/agent/test_telemetry_summary.py", out)
        self.assertIn("scripts/agent/preflight.sh", out)
        self.assertIn("Files changed", out)
        self.assertIn("scripts/agent/telemetry-summary.py", out)
        self.assertIn("progress update: present", out)
        self.assertIn("active plan/feature state: present", out)
        self.assertIn("Final status", out)
        self.assertIn("needs review", out.lower())

    def test_json_output_is_machine_readable(self) -> None:
        result = self.run_summary("--cwd", self.cwd, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["session_id"], "demo-session")
        self.assertEqual(data["cwd"], self.cwd)
        self.assertEqual(data["tool_counts"]["Bash"], 2)
        self.assertEqual(len(data["failed_commands"]), 1)
        self.assertEqual(data["verification"][0]["command"], "scripts/agent/preflight.sh")
        self.assertEqual(data["completion_signals"]["progress update"], "present")

    def test_missing_spool_returns_clear_error(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--spool-dir", str(self.spool / "missing")],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No telemetry spool files found", result.stderr)


if __name__ == "__main__":
    unittest.main()
