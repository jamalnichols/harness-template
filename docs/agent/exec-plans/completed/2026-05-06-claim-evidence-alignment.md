# Active Execution Plan

Plan status: passing
Feature ID: feature-20260506-claim-evidence-alignment
Product spec: not needed; this is harness control-plane behavior.
Last updated: 2026-05-06

## Slice validation
Status: PASS
Risk level: medium
Notes: Medium because this changes completion-time guardrails and release checks. It is bounded to harness docs, templates, state-check, Stop hook, and regression tests.

## User problem
Agents can still claim work is fixed or done after running adjacent tests, even when the claim was not verified at the boundary where the reported problem would actually appear.

## Desired behavior
The harness forces every completion/fix/ready claim to be aligned with an explicit Completion Claim Contract in the active plan: intended claim, falsifier, claim boundary, required evidence, collected evidence, evidence gap, and allowed final claim.

## Scope

In:
- Add the Completion Claim Contract to active-plan template and lifecycle docs.
- Enforce the contract in release-time state checks.
- Enforce final answer honesty in the quiet Stop hook.
- Add state-check and hook regressions.

Out:
- No PreToolUse or PostToolUse hooks.
- No per-surface matrix or hardcoded browser/CLI/mobile rules.
- No broad harness redesign beyond claim-to-evidence alignment.
- No changes to unrelated local `.codex/config.toml` or `.DS_Store` files.

## Risks and pause conditions
- Preserve the quiet-hook philosophy.
- Do not block honest downgraded claims like “local package built; live behavior not verified.”
- Do not make template starter plans fail normal startup checks.

## File routing contract
Required files to read before editing:
- `PROGRESS.md`
- recent `git log --oneline -5`
- `docs/agent/CONTEXT_PACK.md`
- `AGENTS.md`
- `docs/agent/README.md`
- `docs/agent/ENGINEERING_GATES.md`
- `docs/agent/RELEASE_CHECKLIST.md`
- `docs/agent/exec-plans/active/current.md`
- `scripts/agent/state-check.py`
- `.codex/hooks/turn_complete.py`
- `tests/agent/test_state_check.py`
- `tests/hooks/run.sh`
- `tests/hooks/fixtures/*.json`

Allowed files to edit:
- `AGENTS.md`
- `PROGRESS.md`
- `feature_list.json`
- `docs/agent/README.md`
- `docs/agent/ENGINEERING_GATES.md`
- `docs/agent/RELEASE_CHECKLIST.md`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`
- `docs/agent/FAILURE_LOG.md`
- `docs/agent/exec-plans/active/current.md`
- `docs/agent/exec-plans/completed/2026-05-06-claim-evidence-alignment.md`
- `docs/agent/exec-plans/completed/index.md`
- `scripts/agent/state-check.py`
- `scripts/agent/release-check.sh`
- `.codex/hooks/turn_complete.py`
- `tests/agent/test_state_check.py`
- `tests/hooks/run.sh`
- `tests/hooks/fixtures/*.json`

Required commands to run:
- `scripts/agent/start-session.sh` at session start
- RED state-check/hook tests before implementation
- `python3 tests/agent/test_state_check.py`
- `tests/hooks/run.sh`
- `scripts/agent/test-gate.sh`
- `scripts/agent/release-check.sh`
- `git diff --check`

Docs that must be updated:
- `AGENTS.md`
- `docs/agent/README.md`
- `docs/agent/ENGINEERING_GATES.md`
- `docs/agent/RELEASE_CHECKLIST.md`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`
- `docs/agent/FAILURE_LOG.md`
- `docs/agent/exec-plans/active/current.md`
- `feature_list.json`
- `PROGRESS.md`

Gates not applicable, with reasons:
- Browser smoke: no app UI changes; this is harness docs/scripts/hooks.
- Mobile smoke: no mobile app behavior.
- Security deep review: no auth, secrets, permissions, data, dependencies, or production deploy changes.

## Subagent plan
Use subagents: no
Reason: User asked to implement a narrow known plan; one local implementation path is lower thrash than delegation.
Roles/scopes:
- none

## Decision log impact
Decision update required: yes
Reason: Claim-to-evidence alignment is a durable harness philosophy and future agents must not re-litigate it as per-surface rules.

## Implementation approach
1. Add failing state-check tests for the Completion Claim Contract.
2. Add failing Stop-hook fixture tests for overclaim blocking and honest downgrade passing.
3. Implement state-check parsing/enforcement and Stop-hook plan parsing/enforcement.
4. Update docs/templates to route agents through the contract.
5. Run required gates and record evidence.

## Completion Claim Contract
Intended claim: Claim-to-evidence alignment has been implemented in the harness-template control plane.
What would make this false: A final “done/fixed/ready” claim can pass without a filled contract, or can overclaim when the active plan records an evidence gap.
Claim boundary: Harness release checks and the Stop completion hook, because that is where completion claims are allowed or blocked.
Required evidence: RED/GREEN tests for state-check release enforcement and Stop-hook claim enforcement, plus full harness gates.
Evidence collected: RED state-check failures observed in `scripts/agent/start-session.sh`; RED Stop-hook failures observed in `tests/hooks/run.sh`; GREEN `python3 tests/agent/test_state_check.py`; GREEN `tests/hooks/run.sh`.
Evidence gap: none.
Allowed final claim: Claim-to-evidence alignment is implemented in the harness-template control plane, with release-check and diff-check evidence recorded.

## Verification evidence required
- RED state-check test output before implementation.
- RED Stop-hook test output before implementation.
- GREEN `python3 tests/agent/test_state_check.py`.
- GREEN `tests/hooks/run.sh`.
- GREEN `scripts/agent/test-gate.sh`.
- GREEN `scripts/agent/release-check.sh`.
- GREEN `git diff --check`.

## Evidence log
- 2026-05-06: `scripts/agent/start-session.sh` ran. Baseline gates passed with expected template/no-app/gitleaks warnings; working tree had pre-existing `.codex/config.toml` and `.DS_Store` dirt to preserve.
- 2026-05-06: RED `python3 tests/agent/test_state_check.py` observed through `scripts/agent/start-session.sh` after adding contract tests; failures showed state-check did not yet enforce missing/placeholder Completion Claim Contract or open evidence-gap narrowing.
- 2026-05-06: RED `tests/hooks/run.sh` observed after adding missing-contract and evidence-gap fixtures; failures showed the Stop hook did not yet read the active plan contract.
- 2026-05-06: GREEN `python3 tests/agent/test_state_check.py` passed, 9 tests OK.
- 2026-05-06: GREEN `tests/hooks/run.sh` passed, 11 passed / 0 failed.
- 2026-05-06: GREEN `scripts/agent/test-gate.sh` passed telemetry summary tests and state-check tests.
- 2026-05-06: GREEN `scripts/agent/release-check.sh` passed with expected starter-template/no-app/gitleaks warnings.
- 2026-05-06: GREEN `git diff --check` passed.

## Quality evidence update
Required: yes
Reason: This reduces false-completion risk in the harness control plane.

## Completion checklist
- [x] Slice validation is pass or documented refinement/blocker is resolved.
- [x] File routing contract is filled for this slice.
- [x] Diff matches this plan.
- [x] Feature state/evidence updated if tracked during implementation; reset before template release.
- [x] Decision log updated if required.
- [x] Verification evidence recorded.
- [x] Skipped gates are documented with reasons.
- [ ] `PROGRESS.md` updated after final gates.
- [ ] Commit status clear except explicitly preserved unrelated local dirt after final review.
