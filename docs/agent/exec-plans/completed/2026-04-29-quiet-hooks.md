# Completed Execution Plan — Quiet hooks

Plan status: passing
Feature ID: not tracked
Product spec: not needed
Last updated: 2026-04-29

## Slice validation
Status: pass
Risk level: low
Notes: Harness configuration cleanup. Removes per-tool hooks and keeps completion validation in Stop/release gates. No app/runtime behavior, dependencies, secrets, auth, deploys, or migrations.

## User problem
Per-tool hook rows are noisy and interrupt the workflow. The user does not want hard PreToolUse safety brakes, and completion validation should happen only when it matters.

## Desired behavior
Repo-local hooks should not register PreToolUse or PostToolUse. Global LangSmith telemetry should not register PreToolUse or PostToolUse. Completion discipline should remain in the Stop hook and explicit gates.

## Scope

In:
- `.codex/hooks.json`
- `.codex/hooks/pre_tool.py`
- `.codex/hooks/post_tool.py`
- `tests/hooks/run.sh`
- `tests/hooks/fixtures/pre_tool-*.json`
- `README.md`
- `docs/agent/SUBAGENT_COLLECTION.md`
- `docs/agent/DECISIONS.md`
- `PROGRESS.md`
- `~/.codex/hooks.json` local machine config

Out:
- `turn_complete.py` completion hook behavior
- `scripts/agent/test-gate.sh`, `security-gate.sh`, and `release-check.sh` semantics
- LangSmith hook implementation code
- unrelated `.codex/config.toml` max_threads local change

## Risks and pause conditions
- Removing PreToolUse removes hard blocking for destructive commands. This is intentional per user preference.
- Removing PostToolUse removes automatic after-every-tool failure logging. Completion validation already exists in Stop and explicit gates.
- Future telemetry summaries may have less command-level detail unless full per-tool telemetry is re-enabled.

## Subagent plan
Use subagents: no
Reason: Small hook-config cleanup with direct tests; no parallel context needed.
Roles/scopes:
- none

## Decision log impact
Decision update required: yes
Reason: This changes the harness hook philosophy from per-tool guardrails to quiet completion-time validation.

## Implementation approach
- Write/update hook tests to fail while PreToolUse/PostToolUse remain registered.
- Remove repo-local PreToolUse and PostToolUse registrations and delete unused hook scripts/fixtures.
- Remove global LangSmith PreToolUse and PostToolUse hooks from `~/.codex/hooks.json`.
- Update docs to explain that validation lives in Stop/release gates, not PostToolUse.

## Verification evidence required
- `tests/hooks/run.sh`
- `scripts/agent/preflight.sh`
- `scripts/agent/release-check.sh`
- `git diff --check`
- Verify `.codex/hooks.json` and `~/.codex/hooks.json` contain no `PreToolUse` or `PostToolUse` events.

## Evidence log
- 2026-04-29: RED verified: `tests/hooks/run.sh` failed with 4 passed, 2 failed while repo hooks still had `PreToolUse` and `PostToolUse`.
- 2026-04-29: GREEN verified: `tests/hooks/run.sh` passed with 6 passed, 0 failed after repo hook cleanup.
- 2026-04-29: PASS: `tests/hooks/run.sh` (6 passed, 0 failed).
- 2026-04-29: PASS: `scripts/agent/test-gate.sh`.
- 2026-04-29: PASS: `scripts/agent/preflight.sh`.
- 2026-04-29: PASS: `scripts/agent/release-check.sh`.
- 2026-04-29: PASS: hook config verification confirmed `.codex/hooks.json` has only `Stop`, and `~/.codex/hooks.json` has no `PreToolUse` or `PostToolUse`.
- 2026-04-29: PASS: `git diff --check`.

## Quality evidence update
Required: yes
Reason: Hook behavior and agent legibility changed.

## Completion checklist
- [x] Slice validation is pass or documented refinement/blocker is resolved.
- [x] Diff matches this plan.
- [x] Feature state/evidence updated if tracked or not applicable.
- [x] Decision log updated if required.
- [x] Verification evidence recorded.
- [x] `PROGRESS.md` updated.
- [ ] Commit status clear.
