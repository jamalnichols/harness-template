# Completed Plans

Append a short record when an active plan is verified and committed.

| Date | Plan | Feature | Commit | Evidence | Caveats |
| --- | --- | --- | --- | --- | --- |
| YYYY-MM-DD | [summary] | [feature id or not tracked] | [hash] | [commands/checks] | [risks/follow-up] |
| 2026-04-29 | Rename recurring harness startup to `scripts/agent/start-session.sh` | not tracked | this commit | shell syntax; start-session; release-check; temp-copy smoke; Codex read-only smoke | starter placeholders remain by design; no app smoke applicable |
| 2026-05-04 | Define meaningful work for startup checks | not tracked | this commit | start-session; validate-slice; preflight; test-gate; security-gate; release-check; git diff --check | active plan reset to template after archiving; no app smoke applicable |
| 2026-05-04 | Enforce active-plan file-routing contract | harness-file-routing-contract | this commit | validate-slice; state-check TDD red/green; test-gate; preflight; security-gate; release-check; git diff --check | active plan reset to new template; no browser/mobile smoke applicable because no app surface |
| 2026-05-06 | Enforce claim-to-evidence alignment before completion claims | feature-20260506-claim-evidence-alignment | this commit | state-check TDD red/green; Stop-hook red/green; test-gate; release-check; git diff --check | active plan reset to new template; no per-surface matrix added |
| 2026-06-16 | Trim harness template to progressive-disclosure discipline | not tracked | this commit | state-check red/green; Stop-hook red/green; doctor; test-gate; security-gate; release-check; dummy filled-plan acceptance; git diff --check | no app/browser/mobile smoke because this template has no app surface; historical docs retain old contract names |
