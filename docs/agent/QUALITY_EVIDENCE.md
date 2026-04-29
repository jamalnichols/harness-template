# Quality Evidence

Track evidence, risks, and confidence movement. Do not use A/B/C/D grades or numeric scores.

## When to update

Update this file when a meaningful slice changes product behavior, architectural risk, reliability, security posture, or agent legibility. Do not update it for tiny copy/comment/formatting edits unless they close or open a known gap.

## Reusable promotion criteria

Confidence in a domain or layer can be promoted only when all relevant evidence exists:

1. Intended behavior is verified by the right gate for the change.
2. Main regression path is covered by an automated test, smoke check, simulator/browser check, or documented manual evidence when automation is not practical.
3. Loading, empty, error, permission, offline, responsive, or rollback states are handled when relevant, or explicitly marked not applicable.
4. No blocking failures remain in the affected area.
5. Repo state is current: active plan evidence, `feature_list.json` when tracked, `PROGRESS.md`, and this file when risk changed.

## Reusable demotion triggers

Confidence must be demoted or marked with a known gap when any of these occur:

1. A related gate fails, flakes repeatedly, or is skipped without a reason.
2. User-visible behavior changes without browser/mobile/manual evidence.
3. A known gap becomes relevant to the current slice.
4. Security, data, auth, payment, permission, dependency, or deploy boundaries become unclear.
5. Evidence is older than the last meaningful change in that domain or layer.
6. The diff expands beyond the active plan without a documented blocker fix.

## Evidence profiles by task type

- UI/product flow: browser or mobile smoke, responsive state, loading/empty/error states, accessibility basics, screenshots when useful.
- API/data/persistence: unit or integration test, error path, retry/idempotency expectations, migration/rollback notes when relevant.
- Auth/payment/security: negative tests, permission checks, secret scan, dependency review, `security-reviewer` for meaningful risk.
- Refactor: behavior-preservation tests, build/typecheck, no public behavior drift unless explicitly planned.
- Harness/docs/tooling: shell/static checks, hook smoke, temp-copy template smoke, no app-specific server required for template validation.

## Product/domain evidence

| Domain | Verified behavior | Recent evidence | Known gaps | Promotion criteria | Demotion triggers | Last verified |
| --- | --- | --- | --- | --- | --- | --- |
| [domain] | [what works] | [commands/browser/mobile evidence] | [untested or risky paths] | [specific evidence needed to increase confidence] | [specific signals that weaken confidence] | YYYY-MM-DD |

## Architecture/layer evidence

| Layer | Boundary evidence | Recent evidence | Known gaps | Promotion criteria | Demotion triggers | Last verified |
| --- | --- | --- | --- | --- | --- | --- |
| [layer] | [boundary rule/evidence] | [commands/review evidence] | [unclear coupling or weak tests] | [stronger evidence needed] | [regression signals] | YYYY-MM-DD |

## Change log

### YYYY-MM-DD

- Changed:
- Evidence added:
- Gaps closed:
- Gaps opened:
- Follow-up:
