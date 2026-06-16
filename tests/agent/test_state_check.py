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
            "last_updated": "2026-06-16",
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

    def custom_plan(self, contract: str = "", *, plan_status: str = "passing") -> str:
        before_contract = f"""
        # Active Execution Plan

        Plan status: {plan_status}
        Feature ID: feature-001
        Product spec: not needed
        Last updated: 2026-06-16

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
        ## Evidence log
        - 2026-06-16: fixture evidence exists.

        ## Quality evidence update
        Required: no
        Reason: test fixture.
        """
        pieces = [
            textwrap.dedent(before_contract).lstrip(),
            textwrap.dedent(contract).strip(),
            textwrap.dedent(after_contract).lstrip(),
        ]
        return "\n\n".join(piece for piece in pieces if piece)

    def completion_contract(
        self,
        *,
        intended: str = "State-check release enforcement is complete.",
        falsifier: str = "Release checks pass despite missing claim evidence at the command boundary.",
        required: str = "State-check regression tests pass.",
        evidence: str = "`python3 tests/agent/test_state_check.py` passed in this fixture.",
        gap: str = "none",
        allowed: str = "State-check release enforcement is complete.",
        files_gates: str = "Required reads: AGENTS.md. Allowed edits: scripts/agent/state-check.py. Commands run: python3 tests/agent/test_state_check.py. Skipped gates: Browser smoke, because this test has no app.",
    ) -> str:
        return f"""
        ## Completion Contract
        Intended claim: {intended}
        Falsifier: {falsifier}
        Required evidence: {required}
        Evidence collected: {evidence}
        Evidence gap: {gap}
        Allowed final claim: {allowed}
        Files & gates: {files_gates}
        """

    def old_two_contract_plan(self) -> str:
        return """
        ## File routing contract
        Required files to read before editing:
        - `AGENTS.md`
        Allowed files to edit:
        - `scripts/agent/state-check.py`
        Required commands to run:
        - `python3 tests/agent/test_state_check.py`
        Docs that must be updated:
        - `docs/agent/exec-plans/active/current.md`
        Gates not applicable, with reasons:
        - Browser smoke: not applicable because this test has no app.

        ## Completion Claim Contract
        Intended claim: State-check release enforcement is complete.
        What would make this false: Release checks pass despite missing claim evidence.
        Claim boundary: `scripts/agent/state-check.py --release`.
        Required evidence: State-check regression tests pass.
        Evidence collected: `python3 tests/agent/test_state_check.py` passed in this fixture.
        Evidence gap: none
        Allowed final claim: State-check release enforcement is complete.
        """

    def test_release_fails_old_two_section_plan_with_clear_missing_completion_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, self.custom_plan(self.old_two_contract_plan()))

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("missing required section: Completion Contract", result.stderr)

    def test_release_fails_custom_plan_with_unfilled_files_and_gates_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(
                root,
                self.custom_plan(self.completion_contract(files_gates="[List files]")),
            )

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Files & gates", result.stderr)

    def test_release_passes_custom_plan_with_filled_completion_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, self.custom_plan(self.completion_contract()))

            result = self.run_state_check(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS: harness state check complete", result.stdout)

    def test_release_fails_custom_plan_missing_completion_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, self.custom_plan(""))

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Completion Contract", result.stderr)

    def test_release_fails_custom_plan_with_placeholder_completion_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(
                root,
                self.custom_plan(self.completion_contract(intended="[Claim]")),
            )

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Intended claim", result.stderr)

    def test_release_fails_passing_plan_with_empty_evidence_collected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(
                root,
                self.custom_plan(self.completion_contract(evidence="[Evidence collected]")),
            )

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Evidence collected", result.stderr)

    def test_release_passes_complete_claim_contract_with_no_gap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, self.custom_plan(self.completion_contract()))

            result = self.run_state_check(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS: harness state check complete", result.stdout)

    def test_release_fails_open_gap_without_narrower_allowed_claim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(
                root,
                self.custom_plan(
                    self.completion_contract(
                        intended="The live preview button is fixed.",
                        gap="Live wp-admin click was not verified.",
                        allowed="The live preview button is fixed.",
                    )
                ),
            )

            result = self.run_state_check(root)

            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Allowed final claim", result.stderr)

    def test_release_passes_open_gap_with_narrower_allowed_claim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(
                root,
                self.custom_plan(
                    self.completion_contract(
                        intended="The live preview button is fixed.",
                        gap="Live wp-admin click was not verified.",
                        allowed="Local package built; live behavior not verified.",
                    )
                ),
            )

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

        ## Completion Contract
        Intended claim: [Claim the agent wants to make.]
        Falsifier: [What would make the claim false, and where it would show.]
        Required evidence: [Evidence needed before making the intended claim.]
        Evidence collected: [Evidence collected this turn.]
        Evidence gap: [Missing evidence, or none.]
        Allowed final claim: [Strongest honest claim supported by evidence.]
        Files & gates: [Required reads; allowed edits; commands run; skipped gates with reasons.]

        ## Subagent plan
        Use subagents: no
        Reason: [Use `yes` only when roles reduce risk or context load.]
        Roles/scopes:
        - [none]

        ## Decision log impact
        Decision update required: no
        Reason: [Update `DECISIONS.md` only when this creates durable product or technical direction.]

        ## Evidence log
        - [Add dated command results, claim-boundary notes, or explicit non-applicable checks.]
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_base_harness(root, template_plan)

            result = self.run_state_check(root)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("active execution plan still contains starter placeholders", result.stdout)


if __name__ == "__main__":
    unittest.main()
