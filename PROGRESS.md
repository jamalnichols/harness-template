# Progress Notes

Use this file as durable session memory. Append, do not rewrite history casually.

## Template

### Goal
[What we set out to do.]

### Starting checks
- Progress notes read:
- Recent git log checked:
- Dev-server smoke test:
- Current branch/status:
- Subagents evaluated/used:

### Completed
- ...

### Validation status
- PASS/WARN/FAIL: ...

### Notes / gotchas
- ...

### Next steps
- ...

## 2026-04-29 — Removed query-submission hook from harness template

### Goal
Remove the hook that ran on every user query after confirming it only performed prompt secret blocking and broad/vague prompt nudges.

### Starting checks
- Inspected `.codex/hooks/validate_prompt.py` directly.
- Confirmed it only looked for secret-shaped prompt text and broad/vague request patterns, then returned either a block or advisory system message.
- Confirmed the folder still is not a git repo, so validation used both local checks and temp git copies.

### Completed
- Removed the query-submission hook from `.codex/hooks.json`.
- Deleted `.codex/hooks/validate_prompt.py`.
- Deleted the prompt-hook fixtures from `tests/hooks/fixtures/`.
- Updated `tests/hooks/run.sh` to test bootstrap-safe `PreToolUse` command resolution instead.
- Removed related docs and security-gate exclusions.
- Kept explicit slice validation as a script/docs/release discipline instead of a prompt-time hook.

### Validation status
- PASS: shell syntax for `init.sh`, `scripts/agent/*.sh`, and `tests/hooks/run.sh`.
- PASS: Python AST parse for `scripts/agent/state-check.py` and remaining `.codex/hooks/*.py`.
- PASS: JSON validation for hook config, feature list, Claude local settings, and remaining hook fixtures.
- PASS: TOML validation for `.codex/agents/*.toml`.
- PASS: repository scan found no remaining prompt-submit hook references.
- PASS: `tests/hooks/run.sh` reported 13 passed, 0 failed.
- PASS: `./init.sh`.
- PASS: `scripts/agent/release-check.sh` outside git with expected template/no-app/no-gitleaks warnings.
- PASS: `scripts/agent/context-pack.sh` generated successfully; `CONTEXT_PACK.md` was reset to its template stub afterward.
- PASS: temp git-backed `scripts/agent/release-check.sh` and `git diff --check`.

### Notes / gotchas
- Secrets are no longer blocked at prompt time by this harness. Runtime safety still lives in pre-tool, post-tool, security-gate, release-check, and explicit slice-validation docs/scripts.
- The template intentionally keeps starter-placeholder warnings until a real project fills in the product, architecture, reliability, decisions, feature list, and active plan.

## 2026-04-29 — Initialized harness template git repository

### Goal
Make `/Users/user/Desktop/VSCode/harness-template` a Git repository with a clean initial commit.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes; repository was not initialized yet, so `git log --oneline -5` returned `fatal: not a git repository`.
- Dev-server smoke test: not applicable; this is a harness-template repository with no `package.json`, app framework marker, or configured start command. `./init.sh` confirmed no startup command is configured.
- Current branch/status: initialized `main`; staged the intended template files for the first commit.
- Subagents evaluated/used: evaluated; not used because this was a small repository setup task with no parallel risk-reduction benefit.

### Completed
- Ran `git init -b main`.
- Staged the non-ignored harness-template files for the initial commit.
- Created the root commit with message `Initialize harness template repository`.
- Left ignored local files out of the commit according to existing ignore rules (`.github/instructions/codacy.instructions.md`) and local/global ignore behavior (`.claude/settings.local.json`).

### Validation status
- PASS: `./init.sh` ran; no app/start command is configured, so browser/dev-server smoke is not applicable.
- PASS: `scripts/agent/preflight.sh`.
- PASS: `scripts/agent/release-check.sh`.
- PASS: `git diff --cached --check`.
- WARN: starter placeholders remain in the template docs/feature list by design.
- WARN: no `package.json`; JS/web gates and app smoke tests are not applicable.
- WARN: `gitleaks` is not installed; fallback secret scan found no obvious credentials.

### Notes / gotchas
- This initial repository is a reusable template snapshot, not a filled-in app repo.
- `.claude/settings.local.json` remains present locally but ignored; force-add it only if this template should intentionally ship Claude-local permissions.

### Next steps
- None for repository initialization. Customize the starter template docs when this is copied into a real app repo.
