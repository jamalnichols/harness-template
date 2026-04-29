# Reusable Codex Harness Kit

A repo-native Codex operating system for serious software projects: short router instructions, durable repo knowledge, mechanical gates, and optional subagents.

## Install into a repo

From the target repo root:

```sh
cp -R /path/to/harness-template/. .
chmod +x scripts/agent/*.sh .codex/hooks/turn_complete.py
scripts/agent/sync-global-agents.sh
scripts/agent/start-session.sh
```

`sync-global-agents.sh` refreshes the repo-local `.codex/agents/` snapshot from your canonical global agents in `~/.codex/agents/`.

## Fill in first

- `docs/agent/README.md` explains when each `docs/agent` file is read or written
- `feature_list.json`
- `docs/agent/PRODUCT_BRIEF.md`
- `docs/agent/ARCHITECTURE.md`
- `docs/agent/RELIABILITY.md`
- `docs/agent/SLICE_VALIDATION.md`
- `docs/agent/DECISIONS.md`
- `docs/agent/exec-plans/active/current.md`
- optional repo overrides for `INSTALL_CMD`, `VERIFY_CMD`, and `START_CMD`

## Default loop

```text
Start → start-session.sh → slice validation → feature + active plan
→ subagent/decision decision → context pack → implement one slice
→ test/security/browser/mobile gates → review agents when useful
→ release check → progress update → commit
```

## Core commands

```sh
scripts/agent/start-session.sh
scripts/agent/doctor.sh
scripts/agent/state-check.py
scripts/agent/context-pack.sh
scripts/agent/preflight.sh
scripts/agent/test-gate.sh
scripts/agent/security-gate.sh
scripts/agent/smoke-browser.sh http://localhost:3000
scripts/agent/smoke-mobile.sh
scripts/agent/release-check.sh
scripts/agent/telemetry-summary.py
```

## Telemetry summary

If LangSmith hook telemetry is enabled locally, summarize the latest matching Codex session with:

```sh
scripts/agent/telemetry-summary.py
scripts/agent/telemetry-summary.py --session <session-id>
scripts/agent/telemetry-summary.py --json
```

This reads `~/.codex/langsmith-spool/*.jsonl` only. It does not require LangSmith Cloud upload or an API key. In the default quiet-hook setup, future summaries may have less command-level detail because per-tool telemetry is disabled.

## Autonomy model

Codex may edit, test, and commit bounded verified slices. It must pause before risky dependencies, migrations, auth/payment changes, production data, secrets, destructive git, production deploys, or broad refactors not represented by the active plan.
