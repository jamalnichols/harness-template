# Active Execution Plan

Plan status: passing
Feature ID: harness-telemetry-summary
Product spec: not needed
Last updated: 2026-04-29

## Slice validation
Status: pass
Risk level: low
Notes: One read-only local CLI utility plus tests/docs. No cloud upload, secrets, auth, production data, migrations, dependencies, or deploys.

## User problem
Raw Codex hook telemetry is too noisy to help during debugging; the user needs a compact run story that shows prompts, tool use, failures, verification, and caveats.

## Desired behavior
Add a local command that reads redacted LangSmith hook JSONL spool files and summarizes the latest relevant Codex session.

## Scope

In:
- `scripts/agent/telemetry-summary.py`
- `.codex/hooks/post_tool.py`
- `tests/agent/test_telemetry_summary.py`
- `scripts/agent/test-gate.sh`
- `scripts/agent/doctor.sh`
- `tests/hooks/run.sh`
- `README.md`
- `PROGRESS.md`
- completed execution-plan archive after verification

Out:
- LangSmith Cloud upload behavior
- `~/.codex/hooks/langsmith_codex_hook.py`
- `~/.codex/hooks.json`
- LLM-generated summaries
- destructive cleanup of local spool files

## Risks and pause conditions
- Do not expose secrets. The command must be read-only and keep outputs truncated.
- Do not require LangSmith Cloud or a LangSmith API key.
- Do not add package dependencies.
- Pause before changing global hook wiring.

## Subagent plan
Use subagents: no
Reason: Small, well-scoped utility with local fixtures; parent Codex can implement and verify faster than delegating.
Roles/scopes:
- none

## Decision log impact
Decision update required: yes
Reason: This establishes a durable harness command for consuming hook telemetry locally.

## Implementation approach
- Write failing fixture-based tests first for latest-session selection, failure detection, verification extraction, completion-signal detection, and JSON output.
- Implement a deterministic Python CLI over JSONL spool files.
- Fix the post-tool false positive discovered during verification so telemetry summary output does not create fake gate failures.
- Wire the test into `scripts/agent/test-gate.sh` and add the script to `doctor.sh` required files/syntax checks.
- Document usage in `README.md`.

## Verification evidence required
- Failing telemetry-summary test before implementation.
- Failing post-tool false-positive regression before hook fix.
- Passing telemetry-summary and hook regression tests after implementation.
- `scripts/agent/telemetry-summary.py --spool-dir tests/agent/fixtures/telemetry-summary --cwd /tmp/demo-repo`.
- `scripts/agent/test-gate.sh`.
- `scripts/agent/preflight.sh`.
- `scripts/agent/release-check.sh`.
- `git diff --check`.

## Evidence log
- 2026-04-29: RED verified: `python3 tests/agent/test_telemetry_summary.py` failed because `scripts/agent/telemetry-summary.py` did not exist.
- 2026-04-29: GREEN verified: `python3 tests/agent/test_telemetry_summary.py` passed (3 tests, OK).
- 2026-04-29: RED verified for hook false positive: `tests/hooks/run.sh` failed with 13 passed, 1 failed before `.codex/hooks/post_tool.py` stripped telemetry summary sections.
- 2026-04-29: GREEN verified for hook regression: `tests/hooks/run.sh` passed (14 passed, 0 failed).
- 2026-04-29: Smoke verified: `scripts/agent/telemetry-summary.py --cwd /Users/user/Desktop/VSCode/harness-template --max-items 6` produced a local summary from the current spool.
- 2026-04-29: PASS: `scripts/agent/test-gate.sh`.
- 2026-04-29: PASS: `scripts/agent/preflight.sh`.
- 2026-04-29: PASS: `scripts/agent/release-check.sh`.
- 2026-04-29: PASS: `git diff --check`.
- 2026-04-29: Browser/dev-server smoke not applicable; harness-template has no app framework markers, no `package.json`, and no configured `START_CMD`.
- 2026-04-29: `feature_list.json` and active `current.md` were restored to starter template state for bootstrap cleanliness; this completed plan and `PROGRESS.md` carry the template-repo feature evidence.

## Quality evidence update
Required: no
Reason: Local developer-harness utility only; no product/runtime risk change.

## Completion checklist
- [x] Slice validation is pass or documented refinement/blocker is resolved.
- [x] Diff matches this plan.
- [x] Feature state/evidence updated if tracked. Completed-plan archive used instead of leaving template `feature_list.json` customized.
- [x] Decision log updated if required.
- [x] Verification evidence recorded.
- [x] `PROGRESS.md` updated.
- [ ] Commit status clear.
