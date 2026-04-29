# Completed Plan — Start-session command rename

Plan status: completed
Feature ID: not tracked
Product spec: not needed
Last updated: 2026-04-29

## Slice validation
Status: pass
Risk level: low
Notes: Bounded harness command-lifecycle cleanup. The initial short slice-validator wording was blocked because `session` is treated as a high-risk keyword; the refined request with explicit scope boundaries passed.

## User problem
The harness told agents to run `./init.sh` at the start of every meaningful session, but `init` reads like a one-time clone/bootstrap command.

## Desired behavior
The recurring session startup command is clearly named `scripts/agent/start-session.sh`, and active template docs no longer depend on a misleading root `init.sh` entrypoint.

## Scope

In:
- `AGENTS.md`
- `README.md`
- `docs/agent/README.md`
- `docs/agent/RELIABILITY.md`
- `docs/agent/DECISIONS.md`
- `docs/agent/QUALITY_EVIDENCE.md`
- `docs/agent/exec-plans/active/current.md`
- `docs/agent/exec-plans/completed/`
- `scripts/agent/start-session.sh`
- `scripts/agent/doctor.sh`
- `scripts/agent/preflight.sh`
- `scripts/agent/release-check.sh`
- `scripts/agent/telemetry-summary.py`
- `PROGRESS.md`

Out:
- App-specific package or dev-server setup.
- Global Codex config changes.
- The unrelated local `.codex/config.toml` change.

## Implementation notes
- Renamed root `init.sh` to `scripts/agent/start-session.sh`.
- Updated startup/install docs and required-file checks.
- Updated telemetry verification command detection to the new startup command.
- Tightened active-plan placeholder detection so Markdown checkboxes do not look like starter placeholders.
- Kept the active plan reset to starter-template state after archiving this completed plan.

## Verification evidence
- PASS: `scripts/agent/validate-slice.sh "Update only the harness startup command files so agents run scripts/agent/start-session.sh instead of root init. Do not change app behavior, auth, production deploys, secrets, or dependencies. Verify with shell syntax, start-session, release-check, temp-copy smoke, and Codex read-only smoke."`
- PASS: `bash -n scripts/agent/start-session.sh scripts/agent/*.sh tests/hooks/run.sh`
- PASS: `scripts/agent/start-session.sh`
- PASS: `git diff --check`
- PASS: active-doc grep found no remaining `./init.sh`/`init.sh` references in `AGENTS.md`, `README.md`, `docs/agent/README.md`, `docs/agent/RELIABILITY.md`, or `scripts/agent/` after the rename.
- PASS: final `scripts/agent/release-check.sh` after resetting the active plan to the starter template.
- PASS: temp-copy smoke from `/tmp/harness-start-session-smoke.2LFwGr`: copied the working template outside the repo, restored unrelated `.codex/config.toml`, initialized git, ran `scripts/agent/sync-global-agents.sh`, and ran `scripts/agent/start-session.sh`.
- PASS: read-only `codex exec --ephemeral -C /tmp/harness-start-session-smoke.2LFwGr -s read-only ...` reported that `AGENTS.md` points to `scripts/agent/start-session.sh` and does not require root `init.sh`.

## Caveats
- Historical progress notes and completed plans may still mention `./init.sh`; those are intentionally not rewritten.
- Starter placeholders remain in the template docs by design.
- No app dev-server smoke applies because this is a harness-template repo with no app/package/start command.
