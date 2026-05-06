# AGENTS.md — Codex Harness Router

## Purpose
This repo uses Codex to ship bounded, verified software slices. Keep chat disposable; keep durable state in repo files.

## Start Here
At the start of meaningful work:

Meaningful work means any task where Codex may change repo state, rely on current repo state, or make a claim that depends on current repo state. This includes implementation, debugging, repo-specific explanation, script/hook/config changes, planning a non-trivial slice, reviewing current wiring, preparing a commit/PR/deploy/handoff, or resuming after context may be stale.

Quick chat-only answers do not need the full startup path when they do not require current repo inspection, file changes, commands, or verification. Examples: a simple definition, wording rewrite, or general explanation. When unsure, treat the task as meaningful work.

1. Read `PROGRESS.md`, recent `git log --oneline -5`, and `docs/agent/CONTEXT_PACK.md` if present.
2. Run `scripts/agent/start-session.sh` unless the user explicitly says not to.
3. Inspect `docs/agent/README.md`, `feature_list.json`, and `docs/agent/exec-plans/active/current.md`.
4. Check `git status --short` before editing.
5. If the repo has an app and known dev command, run the lightest app-health or browser smoke check.

## Artifact Routing Kernel
For meaningful work, route artifacts this way:

- Read first: `PROGRESS.md`, recent git log, `docs/agent/CONTEXT_PACK.md` if present, `docs/agent/README.md`, `feature_list.json`, `docs/agent/exec-plans/active/current.md`, and `git status --short`.
- Run first: `scripts/agent/start-session.sh`, unless the user explicitly says not to.
- Plan before editing: fill the active plan's file-routing contract and Completion Claim Contract so the claim, falsifier, claim boundary, required evidence, evidence gap, and allowed final claim are explicit before work starts.
- Update during/after work: active plan evidence, `feature_list.json` when tracked, `PROGRESS.md`, and `DECISIONS.md` / `QUALITY_EVIDENCE.md` only when the active plan says they are required.
- Verify before done: run the smallest trustworthy gates and keep the final claim no stronger than the evidence recorded at the claim boundary. Missing or skipped gates are not passes unless named with reasons and reflected in the allowed final claim.

Keep this kernel compact. The full file-by-file lifecycle table lives in `docs/agent/README.md`.

## Source-of-Truth Map
- Docs lifecycle router: `docs/agent/README.md`
- Product baseline: `docs/agent/PRODUCT_BRIEF.md`
- Durable product specs: `docs/agent/product-specs/`
- Slice gate: `docs/agent/SLICE_VALIDATION.md`
- Active execution plan: `docs/agent/exec-plans/active/current.md`
- Plan policy/history: `docs/agent/PLANS.md`, `docs/agent/exec-plans/completed/`, `docs/agent/exec-plans/tech-debt-tracker.md`
- Feature state: `feature_list.json`
- Durable decisions: `docs/agent/DECISIONS.md`
- Architecture map: `docs/agent/ARCHITECTURE.md`
- Reliability/startup/golden paths: `docs/agent/RELIABILITY.md`
- Frontend/UI rules when relevant: `docs/agent/FRONTEND.md`
- Quality evidence, not grades: `docs/agent/QUALITY_EVIDENCE.md`
- Subagent routing: `docs/agent/SUBAGENT_COLLECTION.md`
- Failures and release: `docs/agent/FAILURE_LOG.md`, `docs/agent/RELEASE_CHECKLIST.md`

## Work Rules
- Work on one feature at a time.
- Only start the next feature after the current one passes end-to-end verification.
- Do not “also refactor” feature B while implementing feature A.
- Refactors must either be inside the current verified slice or become their own tracked feature/plan.
- Keep changes inside the active plan unless a blocker requires a narrow supporting fix.
- Prefer repo artifacts over chat summaries.

### Hotfix carve-out
A user-blocking hotfix may interrupt the active feature. Steps:

1. Mark the current feature `paused` in `feature_list.json`.
2. Move `docs/agent/exec-plans/active/current.md` to `docs/agent/exec-plans/active/paused-<feature-id>.md`.
3. Add the hotfix to `feature_list.json` with status `in_progress`; update `active_feature_id`.
4. Write a fresh `current.md` for the hotfix.
5. Ship + verify the hotfix; mark it `passing`.
6. Restore the prior plan: rename `paused-<id>.md` back to `current.md`, set the prior feature to `in_progress`, and reset `active_feature_id`.

Only one feature may hold `in_progress` at any time. `paused` is the only acceptable status for the deferred feature.

## Before Code
For meaningful work:

1. Validate or refine the request against `SLICE_VALIDATION.md`.
2. Convert the request into one active plan.
3. Link the relevant `feature_list.json` item.
4. Link or create a product spec only when durable product behavior changes.
5. Record the subagent decision in the active plan: `no` for simple work, `yes` only when roles reduce risk or context load.
6. Record whether `DECISIONS.md` must change.
7. Fill the active plan file-routing contract: required files to read, allowed files to edit, required commands to run, docs that must be updated, and skipped gates with reasons.
8. Fill the active plan Completion Claim Contract: intended claim, falsifier, claim boundary, required evidence, evidence collected, evidence gap, and allowed final claim.
9. State in-scope, out-of-scope, risk, and verification evidence.

## Verification
Use the smallest trustworthy set of gates:

```sh
scripts/agent/preflight.sh
scripts/agent/test-gate.sh
scripts/agent/security-gate.sh
scripts/agent/smoke-browser.sh <url>
scripts/agent/smoke-mobile.sh
scripts/agent/release-check.sh
```

Missing checks are not passes. If a check is not applicable, say why.

## Pause Before
- production dependencies
- database migrations or data rewrites
- auth, payments, subscriptions, roles, or permissions
- production data, secrets, deploy config, or production deploys
- destructive git commands
- broad refactors not represented by the active plan

## Done Means
Before claiming completion:

- active plan scope matches the diff
- active plan file-routing contract is filled for non-template work
- active plan Completion Claim Contract is filled, and the final message does not exceed its allowed final claim
- slice validation is pass, or any refinement/blocker is resolved
- required verification ran and evidence is recorded
- `feature_list.json` is updated when the work maps to a feature
- `DECISIONS.md` is updated when the active plan says a durable decision changed
- `PROGRESS.md` is updated
- `QUALITY_EVIDENCE.md` is updated only when product/codebase risk changed
- release check ran, or any skipped checks are named with reasons
- commit status is clear
