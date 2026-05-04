#!/usr/bin/env python3
"""Regression tests for harness state-check release enforcement."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
STATE_CHECK = REPO_ROOT / "scripts/agent/state-check.py"


class StateCheckReleaseContractTests(unittest.TestCase):
    def run_state_check(self, root: Path) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["HARNESS_ROOT"] = str(root)
        return subprocess.run(
            ["python3", str(STATE_CHECK), "--release"],
            cwd=REPO_ROOT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def write_base_harness(self, root: Path, plan_text: str) -> None:
        docs = root / "docs/agent"
        active = docs / "exec-plans/active"
        active.mkdir(parents=True)
        (active / "current.md").write_text(textwrap.dedent(plan_text).lstrip())

        feature_list = {
            "schema_version": "1.0",
            "project": "state-check-test",
            "last_updated": "2026-05-04",
            "active_feature_id": "feature-001",
            "features": [
                {
                    "id": "feature-001",
                    "status": "in_progress",
                    "evidence": ["planned"],
                }
            ],
        }
        (root / "feature_list.json").write_text(json.dumps(feature_list) + "\n")

        for rel in [
            "PRODUCT_BRIEF.md",
            "ARCHITECTURE.md",
            "RELIABILITY.md",
            "DECISIONS.md",
            "FRONTEND.md",
        ]:
            (docs / rel).write_text("Filled harness document for tests.\n")

    def custom_plan(self, extra_sections: str = "") -> str:
        before_contract = """
        # Active Execution Plan

        Plan status: passing
        Feature ID: feature-001
        Product spec: not needed
        Last updated: 2026-05-04

        ## Slice validation
        Status: pass
        Risk level: medium
        Notes: bounded harness validation test.

        ## User problem
        Agents need deterministic release checks.

        ## Desired behavior
        Release state check enforces the active plan contract.

        ## Scope
        In:
        - scripts/agent/state-check.py
        Out:
        - app behavior

        ## Risks and pause conditions
        - Pause before touching global config.

        ## Subagent plan
        Use subagents: no
        Reason: single-file test fixture.
        Roles/scopes:
        - none

        ## Decision log impact
        Decision update required: no
        Reason: test fixture.

        ## Implementation approach
        - Run state check.
        """

        after_contract = """
        ## Verification evidence required
        - `python3 tests/agent/test_state_check.py`

        ## Evidence log
        - 2026-05-04: fixture evidence exists.

        ## Quality evidence update
        Required: no
        Reason: test fixture.
        """
        pieces = [
            textwrap.dedent(before_contract).lstrip(),
            textwrap.dedent(extra_sections).strip(),
            textwrap.dedent(after_contract).lstrip(),
        ]
        return "\n\n".join(piece for piece in pieces if piece)

    def filled_contract(self) -> str:
        return """
        ## File routing contract
        Required files to read before editing:
        - `AGENTS.md`
        - `docs/agent/README.md`
        Allowed files to edit:
        - `scripts/agent/state-check.py`
        - `tests/agent/test_state_check.py`
        Required commands to run:
        - `python3 tests/agent/test_state_check.py`
        Docs that must be updated:
        - `docs/agent/exec-plans/active/current.md`
        - `PROGRESS.md`
        Gates not applicable, with reasons:
        - Browser smoke: not applicable because this test has no app.
        """

    def test_release_fails_custom_plan_missing_file_routing_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, self.custom_plan())

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("File routing contract", result.stderr)

    def test_release_fails_custom_plan_with_unfilled_contract_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(
                root,
                self.custom_plan(
                    """
                    ## File routing contract
                    Required files to read before editing:
                    - [List files]
                    Allowed files to edit:
                    - `scripts/agent/state-check.py`
                    Required commands to run:
                    - `python3 tests/agent/test_state_check.py`
                    Docs that must be updated:
                    - `PROGRESS.md`
                    Gates not applicable, with reasons:
                    - Browser smoke: not applicable because this test has no app.
                    """
                ),
            )

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Required files to read before editing", result.stderr)

    def test_release_passes_custom_plan_with_filled_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, self.custom_plan(self.filled_contract()))

            result = self.run_state_check(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS: harness state check complete", result.stdout)

    def test_release_allows_template_plan_with_unfilled_contract(self) -> None:
        template_plan = """
        # Active Execution Plan

        Plan status: template
        Feature ID: not tracked
        Product spec: not needed
        Last updated: YYYY-MM-DD

        ## Slice validation
        Status: template
        Risk level: [low | medium | high]
        Notes: [Use `SLICE_VALIDATION.md`; pass means bounded enough to implement.]

        ## File routing contract
        Required files to read before editing:
        - [Files Codex must inspect before editing.]
        Allowed files to edit:
        - [Files Codex may change for this slice.]
        Required commands to run:
        - [Commands that prove this slice works.]
        Docs that must be updated:
        - [Durable docs/evidence files that must change.]
        Gates not applicable, with reasons:
        - [Gate]: [Reason]

        ## Subagent plan
        Use subagents: no
        Reason: [Use `yes` only when roles reduce risk or context load.]
        Roles/scopes:
        - [none]

        ## Decision log impact
        Decision update required: no
        Reason: [Update `DECISIONS.md` only when this creates durable product or technical direction.]

        ## Verification evidence required
        - [Command, browser flow, simulator check, or manual evidence.]

        ## Evidence log
        - [Add dated command results, screenshots, browser/mobile notes, or explicit non-applicable checks.]
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, template_plan)

            result = self.run_state_check(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("active execution plan still contains starter placeholders", result.stdout)


if __name__ == "__main__":
    unittest.main()
