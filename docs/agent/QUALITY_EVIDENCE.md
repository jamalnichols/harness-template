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

### 2026-04-29 telemetry-summary TDD red/green

- Trigger: expected TDD red recorded in `FAILURE_LOG.md` before `scripts/agent/telemetry-summary.py` existed.
- Evidence added: `python3 tests/agent/test_telemetry_summary.py` now passes and is wired into `scripts/agent/test-gate.sh`.
- Known gap: parser is deterministic and conservative; unusual command-output formats may need future patterns.

### 2026-04-29 post-tool false-positive guard

- Trigger: `post_tool.py` initially treated telemetry summary output that quoted an earlier failed command as a new gate failure.
- Evidence added: `tests/hooks/run.sh` now includes a regression case for successful gate output followed by telemetry summary text.
- Gaps closed: telemetry summaries can be run after gates without automatically polluting `FAILURE_LOG.md`.


### 2026-04-29 quiet-hook posture

- Changed: Removed per-tool PreToolUse/PostToolUse hooks from the template and global LangSmith config to reduce UI noise.
- Evidence added: `tests/hooks/run.sh` asserts repo `hooks.json` has no PreToolUse/PostToolUse and keeps Stop validation.
- Gaps opened: no hard hook-level destructive-command blocking; this is an intentional user-preference tradeoff.
- Gaps closed: no after-every-tool PostToolUse false-positive failure logging.

### 2026-04-29 start-session command rename

- Changed: Renamed the recurring harness startup entrypoint from root `init.sh` to `scripts/agent/start-session.sh` and updated active docs/gates.
- Evidence added: shell syntax check, `scripts/agent/start-session.sh`, `scripts/agent/release-check.sh`, active-reference grep, temp-copy smoke with `sync-global-agents.sh`, and read-only `codex exec --ephemeral` smoke from the copied template.
- Gaps closed: startup command name now matches its repeatable session-check behavior.
- Gaps opened: no separate one-time bootstrap script exists; current install remains copy + sync agents + start-session.
- Follow-up: add a dedicated bootstrap command only if future first-time setup becomes materially different from session startup.

### 2026-05-04 active-plan file-routing contract

- Changed: Added release-time enforcement for a filled file-routing contract on customized active plans.
- Evidence added: `python3 tests/agent/test_state_check.py` covers missing contract, placeholder contract content, filled contract success, and template-plan tolerance; `scripts/agent/test-gate.sh` runs those tests explicitly.
- Gaps closed: Agents can no longer call a customized plan release-ready while omitting required reads, allowed edits, commands, doc updates, or skipped-gate reasons.
- Gaps opened: Existing starter baseline docs still warn in this template repo; customized release checks can still fail on those if the active plan is not reset before template release.
- Follow-up: Consider converting the active-plan template to a generated scaffold only if manual reset starts causing drift.

### 2026-05-06 claim-to-evidence completion gate

- Changed: Added the Completion Claim Contract as the release/Stop-hook boundary for completion, fix, and ready claims.
- Evidence added: `python3 tests/agent/test_state_check.py` covers missing contracts, placeholder contract fields, no-gap success, evidence-gap overclaim failure, and narrowed-claim success. `tests/hooks/run.sh` covers thin completion blocking, missing-contract blocking, overclaim-with-gap blocking, and honest downgraded-claim passing.
- Gaps closed: Agents can no longer pass the harness by running adjacent checks while omitting the boundary evidence/allowed-claim contract.
- Gaps opened: The narrower-claim check is intentionally heuristic and text-based; agents still need to write clear allowed final claims rather than relying on semantic inference.

### 2026-06-16 merged Completion Contract and lean router

- Changed: Replaced the two active-plan contracts with one Completion Contract and reduced `AGENTS.md` to a lean lifecycle router.
- Evidence added: State-check and Stop-hook regression tests cover the new schema, old-schema rejection, placeholder fields, no-gap success, open-gap narrowing, and honest/dishonest final claims.
- Gaps closed: The harness no longer repeats the file-routing and claim-evidence contract in separate sections.
- Gaps opened: Existing non-template plans written against the old two-section schema need manual migration if reused.
- Follow-up: Revisit risk-tiered ceremony only if the merged contract remains too heavy for small slices.
