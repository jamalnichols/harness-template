# Evaluation Checklist

Use this before accepting a meaningful slice. The verdict is `pass`, `revise`, or `block`; do not assign numeric scores.

## Checklist

- [ ] Slice validity: `SLICE_VALIDATION.md` status is pass, or refinement/blockers are resolved in the active plan.
- [ ] Correctness: implemented behavior matches the active plan and product spec.
- [ ] Verification: required commands/flows ran and evidence is recorded.
- [ ] Scope discipline: diff stayed inside the active plan or explains a narrow blocker fix.
- [ ] Decision hygiene: `DECISIONS.md` is updated when the slice creates durable product or technical direction.
- [ ] Reliability: restart/rerun/golden-path expectations still hold where relevant.
- [ ] Maintainability: the next agent can understand changed files and boundaries.
- [ ] Handoff readiness: `PROGRESS.md`, `feature_list.json`, active plan, and failure log are current.

## Evidence profile used

Profile: UI/product flow | API/data | auth/payment/security | refactor | harness/docs/tooling | other

Required evidence:
- [Command, browser flow, simulator, screenshot, review, or manual check.]

Not applicable:
- [Skipped checks with reasons.]

## Verdict

Verdict: pass | revise | block

Use `block` when verification is missing for meaningful behavior, the slice is unbounded, or a high-risk area lacks explicit scope and review.

## Required follow-up

- Missing evidence:
- Required fixes:
- Non-blocking cleanup:
- Next review trigger:
