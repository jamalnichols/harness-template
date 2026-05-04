# Active Execution Plan

Plan status: passing
Feature ID: harness-file-routing-contract
Product spec: not needed
Last updated: 2026-05-04

## Slice validation
Status: pass
Risk level: high
Notes: `scripts/agent/validate-slice.sh` passed for this bounded harness/tooling change. Risk is high only because this changes release enforcement; no app, auth, data, dependency, deploy, or hook-posture changes are in scope.

## User problem
Agents can still misunderstand or skip which harness files to read, edit, run, or update because the active plan does not make that contract explicit and release checks do not fail on missing contract detail.

## Desired behavior
For every customized non-template active plan, the harness requires an explicit file-routing contract and release-time evidence before work can be called done.

## Scope

In:
- `docs/agent/exec-plans/active/current.md`
- `docs/agent/README.md`
- `scripts/agent/state-check.py`
- `scripts/agent/release-check.sh`
- `tests/agent/`
- `feature_list.json`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`
- `docs/agent/exec-plans/completed/`
- `PROGRESS.md`

Out:
- Repo hook posture except documenting that Stop remains the backstop.
- PreToolUse/PostToolUse hooks.
- App behavior, product behavior, auth, data, dependencies, deploy config, and broad refactors.
- The unrelated local `.codex/config.toml` change.

## Risks and pause conditions
- Pause before reintroducing noisy per-tool hooks.
- Pause before making release checks fail for starter/template plans; templates should warn, not block.
- Pause before adding dependencies or changing global Codex config.

## File routing contract
Required files to read before editing:
- `AGENTS.md`
- `PROGRESS.md`
- `docs/agent/README.md`
- `docs/agent/SLICE_VALIDATION.md`
- `docs/agent/exec-plans/active/current.md`
- `feature_list.json`
- `scripts/agent/state-check.py`
- `scripts/agent/release-check.sh`
- `scripts/agent/test-gate.sh`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`

Allowed files to edit:
- `docs/agent/exec-plans/active/current.md`
- `docs/agent/README.md`
- `scripts/agent/state-check.py`
- `scripts/agent/release-check.sh`
- `scripts/agent/test-gate.sh`
- `tests/agent/test_state_check.py`
- `feature_list.json`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`
- `docs/agent/exec-plans/completed/2026-05-04-file-routing-contract.md`
- `PROGRESS.md`

Required commands to run:
- `scripts/agent/validate-slice.sh "<bounded harness slice>"`
- `python3 tests/agent/test_state_check.py`
- `scripts/agent/test-gate.sh`
- `scripts/agent/preflight.sh`
- `scripts/agent/release-check.sh`
- `git diff --check`

Docs that must be updated:
- `docs/agent/exec-plans/active/current.md`
- `feature_list.json`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`
- `PROGRESS.md`
- `docs/agent/exec-plans/completed/2026-05-04-file-routing-contract.md` after verification

Gates not applicable, with reasons:
- Browser smoke: not applicable because this harness-template repo has no app surface or configured `START_CMD`.
- Mobile smoke: not applicable because this is a harness tooling/template change, not a mobile app change.
- Dependency audit: not applicable because no package/dependency files are changed.

## Subagent plan
Use subagents: no
Reason: User did not request subagents, and this is one tightly coupled harness validation slice where parallel edits would increase merge risk.
Roles/scopes:
- none

## Decision log impact
Decision update required: yes
Reason: This creates a durable harness policy: customized active plans must contain a file-routing contract and release-time evidence.

## Implementation approach
- Add explicit file-routing contract sections to the active-plan template and docs router.
- Update `state-check.py` so release mode fails customized non-template plans that lack required routing/evidence fields.
- Update `release-check.sh` to surface the stricter routing contract checks clearly.
- Add regression tests for template-vs-customized plan behavior.

## Verification evidence required
- Slice validation returns PASS.
- State-check regression tests pass.
- Full harness test gate passes.
- Preflight passes with expected starter-template warnings only after reset.
- State-check regression tests prove customized active-plan contract enforcement; final release check passes after archiving the slice and resetting the active plan to the new template.
- `git diff --check` passes.

## Evidence log
- 2026-05-04: `scripts/agent/validate-slice.sh "Strengthen harness file-routing enforcement..."` returned PASS, risk level high due release enforcement scope.
- 2026-05-04: RED observed: `python3 tests/agent/test_state_check.py` failed before implementation because customized plans missing the file-routing contract still passed state-check.
- 2026-05-04: GREEN: `python3 tests/agent/test_state_check.py` passed with 4 tests after adding release-time contract enforcement.
- 2026-05-04: `scripts/agent/test-gate.sh` passed; telemetry summary tests and state-check tests both passed. Re-run after `test-gate.sh` cleanup also passed.
- 2026-05-04: `scripts/agent/preflight.sh` passed with expected stub-doc warnings for this reusable template repo.
- 2026-05-04: `scripts/agent/security-gate.sh` passed with fallback secret scan; `gitleaks` is not installed and no package dependency audit applies.
- 2026-05-04: `git diff --check` passed.
- 2026-05-04: Diagnostic `scripts/agent/state-check.py --release` on the customized active plan still failed on pre-existing starter baseline docs; final release verification will run after archiving this slice and resetting the active plan to the new template.

## Quality evidence update
Required: yes
Reason: This improves harness/agent legibility and release confidence, and changes release-time enforcement behavior.

## Completion checklist
- [x] Slice validation is pass or documented refinement/blocker is resolved.
- [x] File routing contract is filled for this slice.
- [x] Diff matches this plan.
- [x] Feature state/evidence updated if tracked.
- [x] Decision log updated if required.
- [x] Verification evidence recorded.
- [x] Skipped gates are documented with reasons.
- [x] `PROGRESS.md` updated in the final progress notes.
- [x] Commit status clear except known unrelated `.codex/config.toml` local change.

## Follow-up correction
- 2026-05-04: User correctly noted `AGENTS.md` did not contain a visible artifact routing kernel. Added an explicit compact `## Artifact Routing Kernel` section while keeping the full table in `docs/agent/README.md`.

## Post-archive release verification
- 2026-05-04: `scripts/agent/release-check.sh` passed after archiving this slice and resetting `docs/agent/exec-plans/active/current.md` to the new starter template. Expected warnings remain for starter placeholders/no app/no package/no gitleaks.
- 2026-05-04: `scripts/agent/context-pack.sh` generated successfully; `docs/agent/CONTEXT_PACK.md` was restored to its tracked generated-file stub afterward.
