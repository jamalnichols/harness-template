# Plans

Plans are the harness' execution memory. Use one active plan at a time so Codex can restart without chat history.

## Files

- Active plan: `docs/agent/exec-plans/active/current.md`
- Completed plan index: `docs/agent/exec-plans/completed/index.md`
- Deferred work: `docs/agent/exec-plans/tech-debt-tracker.md`
- Legacy pointer: `docs/agent/TASK_PLAN.md`

## When a plan is required

Create or refresh the active plan before any non-trivial implementation, feature work, bug fix with regression risk, refactor, security-sensitive change, or UI flow change.

Skip a plan only for trivial copy, comment, formatting, or tiny docs edits where verification is obvious.

## Active plan requirements

Every active plan must name:

- feature ID or `not tracked`
- linked product spec or `not needed`
- slice-validation status and risk level
- user problem and desired behavior
- in scope and out of scope
- risks and pause conditions
- subagent decision: `no` or roles/scopes if `yes`
- decision-log impact: whether `DECISIONS.md` must change
- verification evidence required before completion
- progress/evidence updates required at the end

## Product spec rule

Use `docs/agent/product-specs/` when a change creates or changes durable product behavior. Do not create specs for tiny cleanup that does not affect user-facing behavior.

## Completion flow

When a plan is verified and committed, summarize it in `completed/index.md`, reset `active/current.md` to the starter template, and move deferred cleanup to `tech-debt-tracker.md`.

## Hotfix workflow

If a user-blocking issue must interrupt the active feature, follow the carve-out:

1. Pause the active feature: set its `feature_list.json` status to `paused`; clear or update `active_feature_id` after the hotfix entry exists.
2. Park the active plan: `mv docs/agent/exec-plans/active/current.md docs/agent/exec-plans/active/paused-<feature-id>.md`.
3. Track the hotfix as a new entry in `feature_list.json` with status `in_progress`; set `active_feature_id` to the hotfix id.
4. Write a fresh `current.md` from the active-plan template, scoped to the hotfix only.
5. Verify and ship the hotfix; mark it `passing` with evidence.
6. Resume: rename `paused-<id>.md` back to `current.md`, set the prior feature to `in_progress`, and restore `active_feature_id`.

Never run two `in_progress` features at once. `paused` is the carry-over slot.
