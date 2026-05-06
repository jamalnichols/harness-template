# Release Checklist

Use before commit, preview deploy, production deploy, or a user-facing done message.

## Required before commit
- [ ] Diff matches `docs/agent/exec-plans/active/current.md`.
- [ ] Non-template active plan has a filled file-routing contract: required reads, allowed edits, required commands, docs to update, and skipped gates with reasons.
- [ ] Non-template active plan has a filled Completion Claim Contract: intended claim, falsifier, claim boundary, required evidence, evidence collected, evidence gap, and allowed final claim.
- [ ] Slice validation status is pass, or refinement/blockers are resolved in the active plan.
- [ ] `feature_list.json` status/evidence is updated when this maps to a tracked feature.
- [ ] Relevant tests/commands were run and evidence is recorded in the active plan.
- [ ] Evidence was collected at the claim boundary, or any gap is named and reflected in a downgraded allowed final claim.
- [ ] Security review was run or marked not applicable.
- [ ] Open failures in `docs/agent/FAILURE_LOG.md` are resolved or explicitly explained.
- [ ] `docs/agent/DECISIONS.md` was updated if the active plan says a durable decision changed.
- [ ] `docs/agent/QUALITY_EVIDENCE.md` was updated if product/domain risk changed.
- [ ] `PROGRESS.md` is updated.
- [ ] Final review was performed by parent Codex or `ship-reviewer`.

## Required before shareable preview
- [ ] Preview deploy succeeded.
- [ ] Public access verified if sharing externally.
- [ ] Key flow smoke-tested on preview URL.
- [ ] Known caveats documented.

## Release notes
- Changed files:
- Verification:
- Known caveats:
- Suggested commit message:
