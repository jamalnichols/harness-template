# Product Slice Validation

Purpose: stop Codex from treating vague product ambition as executable work.

Default behavior: **refine then gate**.

Codex should first try to rewrite the raw request into one bounded mission ticket. It should pause only when the refined ticket still lacks a safe user outcome, scope boundary, risk boundary, or verification path.

## Harness integration

Record the slice-validation result in `docs/agent/exec-plans/active/current.md` before non-trivial implementation.

- `PASS`: proceed after the active plan names scope, risk, and verification.
- `NEEDS_REFINEMENT`: refine the first slice in the active plan before editing.
- `BLOCKED`: do not implement until the missing user outcome, scope, risk, or verification path is resolved.

Release checks should not accept a meaningful slice that still has `BLOCKED` status.

## Valid product slice checklist

A clear, bounded product slice includes:

- [ ] One user outcome
- [ ] One target surface, flow, component, API, or platform
- [ ] In-scope work
- [ ] Out-of-scope work
- [ ] Acceptance criteria
- [ ] Counter-metric / what must not regress
- [ ] Risk level: low, medium, or high
- [ ] Verification gate

## Status definitions

### PASS
The request is safe to implement after creating/updating the mission ticket.

Required signals:
- clear behavior change
- bounded target surface
- relevant non-goals or allowed scope
- obvious or explicit verification path
- no unbounded high-risk area

### NEEDS_REFINEMENT
The request points in a useful direction but needs a smaller first slice or explicit assumptions.

Codex may propose a refined first slice, then continue only if risk and verification are clear.

### BLOCKED
Codex must pause before implementation.

Blocking conditions:
- no clear user outcome
- no target surface
- no definition of done
- no verification path for meaningful behavior
- high-risk system without explicit boundaries
- broad work like auth, payments, migrations, security, production readiness, or “build the app”

## Risk levels

### Low
Copy, styling, isolated UI states, empty states, simple component behavior.

### Medium
State handling, API integration, persistence, routing, permissions-sensitive UI, mobile navigation.

### High
Auth, payments/subscriptions, production data, database migrations, secrets, deploy config, permissions, encryption/security policy, dependency major upgrades, destructive git.

## Examples

### Blocked

> Build the whole app.

Reason: no bounded user outcome, surface, scope, or verification path.

> Fix auth.

Reason: high-risk system; unclear symptom, user flow, and allowed changes.

> Make it production ready.

Reason: broad security, deploy, performance, and release scope with no definition of done.

> Improve security.

Reason: high-risk and too broad; must name the asset, threat, surface, and verification.

### Needs refinement

> Make onboarding better.

Reason: product area is clear, but outcome and target surface are vague.

Suggested first slice: add a first-run empty-state explainer to the dashboard. Do not change auth, routing, or backend logic. Verify with browser smoke and responsive screenshots.

> Clean up the dashboard.

Reason: surface is named, but “clean up” has no definition of done.

Suggested first slice: fix one visible dashboard layout issue or remove one confirmed redundant module, with before/after verification.

### Pass

> Add an empty state to the projects list when the API returns zero projects. Do not change the API. Include loading, empty, and error states. Verify with unit test and browser smoke.

Reason: target surface, behavior, non-goals, states, and verification are clear.

> Fix mobile nav overlap on the dashboard only; do not touch routing.

Reason: target surface and non-goal are clear. Codex should add an explicit verification gate to the mission ticket before implementation.
