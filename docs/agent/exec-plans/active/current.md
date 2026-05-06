# Active Execution Plan

Plan status: template
Feature ID: not tracked
Product spec: not needed
Last updated: YYYY-MM-DD

## Slice validation
Status: template
Risk level: [low | medium | high]
Notes: [Use `SLICE_VALIDATION.md`; pass means bounded enough to implement.]

## User problem
[Human problem or operational need.]

## Desired behavior
[One bounded behavior change.]

## Scope

In:
- [Allowed files, surfaces, flows, or systems.]

Out:
- [Adjacent systems Codex must not touch.]

## Risks and pause conditions
- [Auth, payments, data, migrations, secrets, deploys, privacy, or architectural boundaries.]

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
- [Gate]: [Reason the gate does not apply.]

## Subagent plan
Use subagents: no
Reason: [Use `yes` only when roles reduce risk or context load.]
Roles/scopes:
- [none]

## Decision log impact
Decision update required: no
Reason: [Update `DECISIONS.md` only when this creates durable product or technical direction.]

## Implementation approach
- [Smallest safe implementation step.]
- [Test/supporting step if needed.]

## Completion Claim Contract
Intended claim: [What the agent wants to say at the end.]
What would make this false: [The falsifier for that claim.]
Claim boundary: [Where the falsifier would appear from the user or operator's perspective.]
Required evidence: [Evidence needed before making the intended claim.]
Evidence collected: [Evidence collected this turn.]
Evidence gap: [Missing evidence, or none.]
Allowed final claim: [Strongest honest final claim supported by the evidence.]

## Verification evidence required
- [Command, browser flow, simulator check, or manual evidence.]

## Evidence log
- [Add dated command results, claim-boundary notes, or explicit non-applicable checks.]

## Quality evidence update
Required: no
Reason: [Update `QUALITY_EVIDENCE.md` only if this changes product/domain risk.]

## Completion checklist
- [ ] Slice validation is pass or documented refinement/blocker is resolved.
- [ ] File routing contract is filled for this slice.
- [ ] Completion Claim Contract is filled for this slice.
- [ ] Diff matches this plan.
- [ ] Feature state/evidence updated if tracked.
- [ ] Decision log updated if required.
- [ ] Verification evidence recorded.
- [ ] Skipped gates are documented with reasons.
- [ ] `PROGRESS.md` updated.
- [ ] Commit status clear.
