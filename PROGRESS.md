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

## 2026-04-29 — Added local telemetry summary command

### Goal
Add a small local command that turns raw Codex/LangSmith hook JSONL telemetry into an operational summary useful for debugging and session review.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `904b343 Initialize harness template repository`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no app framework markers, no `package.json`, and no configured `START_CMD`.
- Current branch/status: `main`; working tree already had an unrelated `.codex/config.toml` change (`max_threads` 3 → 6), left unstaged and not included in the feature commit.
- Subagents evaluated/used: evaluated; not used because this was one bounded parser/hook-regression slice with a small local write scope.

### Completed
- Added `scripts/agent/telemetry-summary.py`, a dependency-free read-only parser for `~/.codex/langsmith-spool/*.jsonl`.
- Added `tests/agent/test_telemetry_summary.py` covering latest-session selection, plain output, JSON output, failed-command detection, verification extraction, changed-file extraction, completion signals, and missing-spool errors.
- Wired the telemetry summary test into `scripts/agent/test-gate.sh` and excluded that harness unittest from pytest autodetection noise.
- Added `scripts/agent/telemetry-summary.py` to `scripts/agent/doctor.sh` required-file and Python syntax checks.
- Documented usage in `README.md`.
- Recorded the local-summary-over-raw-trace decision in `docs/agent/DECISIONS.md`.
- Fixed `.codex/hooks/post_tool.py` false positives where successful gates followed by telemetry summary output could append fake `FAILURE_LOG.md` entries.
- Added a hook regression in `tests/hooks/run.sh` for that false-positive case.
- Archived the feature plan at `docs/agent/exec-plans/completed/2026-04-29-telemetry-summary.md` and restored `feature_list.json` plus active `current.md` to starter-template state for future bootstrap cleanliness.

### Validation status
- PASS: RED step observed: `python3 tests/agent/test_telemetry_summary.py` failed before the production script existed.
- PASS: GREEN step: `python3 tests/agent/test_telemetry_summary.py` passed, 3 tests OK.
- PASS: RED step observed for hook false-positive regression: `tests/hooks/run.sh` failed before the hook fix with 13 passed, 1 failed.
- PASS: GREEN step: `tests/hooks/run.sh` passed with 14 passed, 0 failed.
- PASS: `scripts/agent/telemetry-summary.py --cwd /Users/user/Desktop/VSCode/harness-template --max-items 6` produced the expected local telemetry summary.
- PASS: `scripts/agent/test-gate.sh`.
- PASS: `scripts/agent/preflight.sh`.
- PASS: `scripts/agent/release-check.sh`.
- PASS: `git diff --check`.
- WARN: starter placeholders remain in the template docs/feature list by design.
- WARN: no `package.json`; JS/web gates and browser/dev-server smoke are not applicable.
- WARN: `gitleaks` is not installed; security gate used the fallback scan.

### Notes / gotchas
- The summary command is intentionally conservative. It detects explicit failed process markers and leading failure text, but avoids treating quoted historical failures inside logs/docs as current command failures.
- `post_tool.py` now strips `Codex telemetry summary` sections before gate-failure heuristics, preventing the new summary command from poisoning `FAILURE_LOG.md`.
- The current local spool still contains the intentional TDD red failure, so the summary correctly reports one historical failed command for this session.
- `.codex/config.toml` has an unrelated unstaged `max_threads` change and was not part of this feature.

### Next steps
- Optional later improvement: add `--since`, `--list-sessions`, or an LLM-backed `--explain` mode if deterministic summaries prove useful.

## 2026-04-29 — Added docs/agent lifecycle router

### Goal
Make it clear how Codex knows when to read and write each `docs/agent` artifact, instead of leaving the folder to look like disconnected Markdown files.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `c38ca54 Add local telemetry summary command`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no package/app markers and no configured startup command.
- Current branch/status: `main`; existing unrelated local `.codex/config.toml` change left untouched.
- Subagents evaluated/used: evaluated; not used because this was one bounded documentation/routing slice with no parallel risk reduction.

### Completed
- Added `docs/agent/README.md` as the lifecycle router for when each agent artifact is read or written.
- Updated `AGENTS.md` startup instructions and source-of-truth map to point agents at the lifecycle router.
- Updated root `README.md`, `scripts/agent/doctor.sh`, and `scripts/agent/context-pack.sh` so the router is visible in setup, validation, and restart context.

### Validation status
- PASS: `./init.sh`.
- PASS: `scripts/agent/release-check.sh`.
- PASS: `git diff --check`.
- WARN: starter placeholders remain by design in template docs and feature list.
- WARN: no package/app markers or startup command; dev-server/browser smoke not applicable.
- WARN: `gitleaks` is not installed; security gate used lightweight fallback scan.

### Notes / gotchas
- The harness still relies on Codex respecting `AGENTS.md`; Markdown files are inert unless routed by instructions, generated context, scripts, or hooks.
- `.codex/config.toml` still has an unrelated uncommitted local change and should not be swept into this commit.

### Next steps
- When the template is copied into a real app, fill the product/architecture/reliability placeholders and regenerate `docs/agent/CONTEXT_PACK.md`.


## 2026-04-29 — Quieted per-tool hooks

### Goal
Remove all PreToolUse hooks and stop using PostToolUse for live validation/noisy per-tool messages.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `7b60a3 Document agent artifact lifecycle`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no package/app markers and no configured startup command.
- Current branch/status: `main`; existing unrelated local `.codex/config.toml` change left untouched.
- Subagents evaluated/used: evaluated; not used because this was a small hook-config cleanup with direct regression tests.

### Completed
- Removed repo-local `PreToolUse` and `PostToolUse` registrations from `.codex/hooks.json`; only `Stop` remains.
- Deleted unused repo-local `.codex/hooks/pre_tool.py` and `.codex/hooks/post_tool.py`.
- Removed pre-tool fixtures and rewrote `tests/hooks/run.sh` to assert there are no per-tool hooks while keeping Stop hook coverage.
- Removed global LangSmith `PreToolUse` and `PostToolUse` hooks from `~/.codex/hooks.json`; global hooks now keep `SessionStart`, `UserPromptSubmit`, `PermissionRequest`, and `Stop`.
- Updated `README.md`, `docs/agent/SUBAGENT_COLLECTION.md`, `docs/agent/DECISIONS.md`, and `docs/agent/QUALITY_EVIDENCE.md` to document the quiet-hook posture and the validation tradeoff.
- Archived the completed plan at `docs/agent/exec-plans/completed/2026-04-29-quiet-hooks.md`.

### Validation status
- PASS: RED step observed: `tests/hooks/run.sh` failed while `PreToolUse` and `PostToolUse` were still registered.
- PASS: `tests/hooks/run.sh` passed with 6 passed, 0 failed.
- PASS: `scripts/agent/test-gate.sh`.
- PASS: `scripts/agent/preflight.sh`.
- PASS: `scripts/agent/release-check.sh`.
- PASS: hook config verification confirmed `.codex/hooks.json` has only `Stop` and `~/.codex/hooks.json` has no `PreToolUse` or `PostToolUse`.
- PASS: `git diff --check`.
- WARN: starter placeholders remain in template docs/feature list by design.
- WARN: no `package.json`; JS/web gates and browser/dev-server smoke are not applicable.
- WARN: `gitleaks` is not installed; security gate used the fallback scan.

### Notes / gotchas
- Completion validation already exists in `turn_complete.py`, `AGENTS.md` done criteria, and explicit gates (`test-gate.sh`, `security-gate.sh`, `release-check.sh`), so PostToolUse does not need to validate complicated tasks after every tool call.
- Removing PreToolUse intentionally removes hard destructive-command blocking. This matches the user preference but is a real safety tradeoff.
- Future local telemetry summaries may have less command-level detail because per-tool telemetry is disabled by default.
- `.codex/config.toml` still has an unrelated uncommitted local change and should not be swept into this commit.

### Next steps
- If command-level telemetry is needed for a short debugging session, temporarily re-enable per-tool telemetry in a separate, explicit change.

## 2026-04-29 — Renamed recurring startup command to start-session

### Goal
Remove the misleading root `init.sh` startup path and make the repeatable harness session check explicitly named `scripts/agent/start-session.sh`.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `d739966 Quiet per-tool hooks`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no package/app markers and no configured startup command.
- Current branch/status: `main`; existing unrelated local `.codex/config.toml` change left untouched.
- Subagents evaluated/used: evaluated; not used because this was one bounded command/docs rename with sequential verification.

### Completed
- Renamed `init.sh` to `scripts/agent/start-session.sh` and updated the script wording from “Harness init” to “Harness session start.”
- Updated startup references in `AGENTS.md`, `README.md`, `docs/agent/README.md`, and `docs/agent/RELIABILITY.md`.
- Updated `scripts/agent/doctor.sh` to require `scripts/agent/start-session.sh` instead of root `init.sh`.
- Updated `scripts/agent/telemetry-summary.py` verification-command detection to use `scripts/agent/start-session.sh`.
- Tightened active-plan placeholder detection in `scripts/agent/preflight.sh` and `scripts/agent/release-check.sh` so Markdown checkboxes no longer look like starter placeholders.
- Recorded the durable command-name decision in `docs/agent/DECISIONS.md`, evidence in `docs/agent/QUALITY_EVIDENCE.md`, and the completed plan in `docs/agent/exec-plans/completed/2026-04-29-start-session-command.md`.
- Reset `docs/agent/exec-plans/active/current.md` back to the starter template after archiving the plan.

### Validation status
- PASS: refined slice validation command with explicit scope boundaries.
- PASS: `bash -n scripts/agent/start-session.sh scripts/agent/*.sh tests/hooks/run.sh`.
- PASS: `scripts/agent/start-session.sh`.
- PASS: `scripts/agent/release-check.sh`.
- PASS: `git diff --check`.
- PASS: active-reference grep found no `./init.sh` or `init.sh` references in active startup docs/scripts.
- PASS: temp-copy smoke outside this repo: copied template to `/tmp/harness-start-session-smoke.2LFwGr`, restored unrelated `.codex/config.toml`, initialized git, ran `scripts/agent/sync-global-agents.sh`, then ran `scripts/agent/start-session.sh`.
- PASS: read-only `codex exec --ephemeral` from the temp copy confirmed AGENTS points to `scripts/agent/start-session.sh` and does not require root `init.sh`.
- WARN: starter placeholders remain by design in template docs and feature list.
- WARN: no package/app markers or startup command; dev-server/browser smoke not applicable.
- WARN: `gitleaks` is not installed; security gate used lightweight fallback scan.

### Notes / gotchas
- `scripts/agent/validate-slice.sh` treats the word `session` as high risk because of auth/session use cases; the refined request passed once scope and non-goals were explicit.
- Historical progress notes and completed plans still mention `./init.sh`; those are not active startup instructions and were not rewritten.
- `.codex/config.toml` still has an unrelated uncommitted local change and should not be swept into this commit.

### Next steps
- Add a dedicated one-time bootstrap command only if future setup diverges materially from repeatable session startup.

## 2026-05-04 — Defined meaningful work for startup checks

### Goal
Make the harness definition of “meaningful work” explicit so agents know when the startup path and repo-state checks apply.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `a1a68de Rename harness startup command`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no package/app markers and no configured startup command.
- Current branch/status: `main`; existing unrelated local `.codex/config.toml` change left untouched.
- Subagents evaluated/used: evaluated; not used because this was one small docs-only harness-policy clarification.

### Completed
- Added a compact definition of “meaningful work” to `AGENTS.md` near the startup instructions.
- Mirrored the definition in `docs/agent/README.md` so the lifecycle router is self-contained.
- Added a durable decision entry to `docs/agent/DECISIONS.md`.
- Archived the completed plan at `docs/agent/exec-plans/completed/2026-05-04-meaningful-work-definition.md`.
- Reset `docs/agent/exec-plans/active/current.md` back to the starter template after archiving the slice.

### Validation status
- PASS: `scripts/agent/start-session.sh` before editing, with expected template/no-app/gitleaks/starter-placeholder warnings.
- PASS: `scripts/agent/validate-slice.sh "Define only the ambiguous harness term meaningful work ..."`; risk printed as high because high-risk systems were listed as explicit non-goals.
- PASS: `scripts/agent/preflight.sh`, with expected template/no-app/gitleaks/starter-placeholder warnings.
- PASS: `scripts/agent/test-gate.sh`; telemetry summary tests ran 3 tests OK.
- PASS: `scripts/agent/security-gate.sh`; lightweight fallback used because `gitleaks` is not installed.
- PASS: `scripts/agent/release-check.sh` after archiving/resetting the active plan.
- PASS: `git diff --check`.

### Notes / gotchas
- The definition is intentionally instruction-level only. No hook or gate behavior changed.
- `scripts/agent/release-check.sh` still runs instruction-driven before completion; it is not automatically invoked by repo-local hooks.
- `.codex/config.toml` still has an unrelated uncommitted local change and should not be swept into this commit.

### Next steps
- If agents still skip startup checks, consider a separate enforcement slice that adds a low-noise SessionStart or completion-readiness hook.

## 2026-05-04 — Enforced active-plan file-routing contract

### Goal
Make the harness enforce the approved plan: compact routing in `AGENTS.md`, detailed lifecycle routing in `docs/agent/README.md`, and a required per-slice file-routing contract in the active plan that release checks can fail on.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `77eebc1 Define meaningful work startup threshold`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no app framework markers, no `package.json`, and no configured `START_CMD`.
- Current branch/status: created and worked on `codex/active-plan-routing-contract`; preserved unrelated local `.codex/config.toml` change (`max_threads` 3 -> 6) and did not stage it.
- Subagents evaluated/used: evaluated; not used because the user did not request subagents and this was one tightly coupled harness validation slice.

### Completed
- Added an explicit file-routing contract to `docs/agent/exec-plans/active/current.md`: required files to read, allowed files to edit, required commands, docs to update, and skipped gates with reasons.
- Updated `AGENTS.md`, `docs/agent/README.md`, and `docs/agent/RELEASE_CHECKLIST.md` so the compact router and lifecycle manual both point to the contract.
- Strengthened `scripts/agent/state-check.py --release` so customized non-template active plans fail when the file-routing contract is missing or placeholder-only.
- Updated `scripts/agent/release-check.sh` to require the `File routing contract` section.
- Added `tests/agent/test_state_check.py` covering missing contract failure, placeholder contract failure, filled contract pass, and template-plan tolerance.
- Wired the new unittest into `scripts/agent/test-gate.sh` and updated `scripts/agent/context-pack.sh` to include the file-routing contract in restart context.
- Recorded the durable decision and quality evidence, archived the completed plan, and reset the active plan to the new starter template.

### Validation status
- PASS: `scripts/agent/validate-slice.sh` returned PASS for the bounded harness/tooling slice.
- PASS: TDD red observed first: `python3 tests/agent/test_state_check.py` failed before implementation because missing/placeholder contracts still passed.
- PASS: `python3 tests/agent/test_state_check.py` passed with 4 tests.
- PASS: `scripts/agent/test-gate.sh` passed; telemetry summary tests and state-check tests passed.
- PASS: `scripts/agent/preflight.sh` passed with expected reusable-template stub warnings.
- PASS: `scripts/agent/security-gate.sh` passed; fallback secret scan used because `gitleaks` is not installed.
- PASS: `scripts/agent/release-check.sh` passed after archiving the slice and resetting the active plan to the new template.
- PASS: `scripts/agent/context-pack.sh` generated successfully; `CONTEXT_PACK.md` was restored to its tracked stub afterward.
- PASS: `git diff --check`.
- WARN: starter placeholders remain in template docs/feature list by design.
- WARN: no package/app markers or startup command; browser/mobile smoke not applicable.

### Notes / gotchas
- `scripts/agent/state-check.py --release` on a customized active plan still fails if starter baseline docs remain stubbed. For this reusable template repo, the final release path is archive the completed slice, reset the active plan to the template, then run release-check.
- Template/starter active plans warn rather than fail; customized plans now fail release when the file-routing contract is absent or placeholder-only.
- The quiet-hook posture remains unchanged: Stop hook only, no PreToolUse/PostToolUse reintroduced.

### Next steps
- Optional later improvement: make the active-plan reset/generation a script if manual resets start causing drift.

### Follow-up correction — explicit artifact routing kernel
- User correctly noted that `AGENTS.md` did not visibly contain an artifact routing kernel after the file-routing contract slice.
- Added a compact `## Artifact Routing Kernel` section to `AGENTS.md` instead of leaving the kernel implicit across startup/source-map/before-code/done sections.

## 2026-05-06 — Added claim-to-evidence completion gate

### Goal
Prevent future false “done/fixed/ready” claims by making completion claims align with evidence at the boundary where the claim could be false.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `a832cbc Enforce active plan file routing contract`.
- Dev-server smoke test: not applicable; this is a harness-template control-plane change with no app runtime.
- Current branch/status: `codex/active-plan-routing-contract`; pre-existing unrelated `.codex/config.toml` and `.DS_Store` dirt preserved.
- Subagents evaluated/used: evaluated; not used because the user asked to continue one narrow implementation plan and did not request delegation.

### Completed
- Added the active-plan `Completion Claim Contract` section to the starter template.
- Updated `AGENTS.md`, `docs/agent/README.md`, `docs/agent/ENGINEERING_GATES.md`, and `docs/agent/RELEASE_CHECKLIST.md` to make claim/evidence alignment the abstract completion rule.
- Updated `scripts/agent/state-check.py` and `scripts/agent/release-check.sh` so non-template release checks require a real Completion Claim Contract.
- Updated `.codex/hooks/turn_complete.py` so completion/fix/ready claims are blocked when the contract is missing/incomplete, or when an evidence gap exists and the final answer does not communicate the allowed downgraded claim/caveat.
- Added state-check regressions and Stop-hook fixtures for missing contracts, placeholder contracts, evidence-gap overclaims, and honest downgraded claims.
- Recorded the durable decision in `docs/agent/DECISIONS.md`, evidence in `docs/agent/QUALITY_EVIDENCE.md`, and TDD red steps in `docs/agent/FAILURE_LOG.md`.
- Archived the completed plan at `docs/agent/exec-plans/completed/2026-05-06-claim-evidence-alignment.md` and reset the active plan to the updated starter template.

### Validation status
- PASS: RED state-check tests failed before implementation via `scripts/agent/start-session.sh` / `python3 tests/agent/test_state_check.py`.
- PASS: RED Stop-hook fixtures failed before implementation via `tests/hooks/run.sh`.
- PASS: `python3 tests/agent/test_state_check.py` passed, 9 tests OK.
- PASS: `tests/hooks/run.sh` passed, 11 passed / 0 failed.
- PASS: `scripts/agent/test-gate.sh` passed telemetry summary tests and state-check tests.
- PASS: `scripts/agent/release-check.sh` passed with expected template/no-app/gitleaks warnings.
- PASS: `git diff --check`.

### Notes / gotchas
- The rule stays abstract. It does not encode browser, CLI, mobile, wp-admin, or other per-surface if-statements.
- The Stop hook uses deterministic text checks. When an evidence gap exists, the final answer should include the `Allowed final claim` or the evidence-gap caveat clearly.
- The reusable template still allows placeholder Completion Claim Contract fields in the starter active plan; release checks only hard-fail non-template plans.

### Next steps
- Commit the verified harness update.

## 2026-05-09 — Published harness template to private GitHub repo

### Goal
Create a remote repository so the harness template can be shared with a team and used in deployments.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md` earlier in the session.
- Recent git log checked: yes, current HEAD before publishing was `583131b Add claim evidence completion gate`.
- Dev-server smoke test: not applicable; this is a harness-template repo with no app framework markers and no configured startup command.
- Current branch/status: published from latest committed harness state; pre-existing local `.codex/config.toml` change was intentionally not included.
- Subagents evaluated/used: not used; this was a bounded GitHub publishing task.

### Completed
- Created private GitHub repository: https://github.com/jamalnichols/harness-template
- Set `origin` to `https://github.com/jamalnichols/harness-template.git`.
- Fast-forwarded local `main` to the latest committed harness state and pushed `main` to GitHub.
- Created and pushed tag `v0.1.0` from `HARNESS_VERSION`.
- Added `.DS_Store` ignore rules so local macOS metadata does not pollute team installs.

### Validation status
- PASS: GitHub repo exists as `jamalnichols/harness-template` with visibility `PRIVATE`.
- PASS: remote `origin` is configured.
- PASS: `main` pushed and tracks `origin/main`.
- PASS: tag `v0.1.0` pushed.
- WARN: local `.codex/config.toml` still has an unrelated pre-existing max_threads change and remains uncommitted.

### Notes / gotchas
- Team rollout should use the private repo URL and a pinned tag or commit SHA for repeatability.
- `scripts/agent/sync-global-agents.sh` still assumes canonical agents exist in `~/.codex/agents`; onboarding docs should call this out or vendor those agents.

### Next steps
- Add a short team rollout guide or bootstrap installer if this will be used by more than one repo.

## 2026-05-30 — Reviewed external Codex operating docs against harness template

### Goal
Review two external Codex guidance documents from `/Users/user/Documents/Codex/2026-05-30/i-m-feeling-blocked-right-now/outputs/` and explain how they fit with this harness-template repo.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, current HEAD was `b1e870a Document harness template GitHub publishing`.
- Dev-server smoke test: not applicable; `scripts/agent/start-session.sh` found no package/app markers and no configured startup command.
- Current branch/status: `main`; pre-existing local `.codex/config.toml` change remains unstaged and unrelated.
- Subagents evaluated/used: evaluated; not used because this was a direct documentation review with small context.

### Completed
- Ran `scripts/agent/start-session.sh`; preflight, hook fixtures, state-check tests, telemetry-summary tests, and security fallback checks passed with expected template/no-app warnings.
- Reviewed `codex-product-engineering-operating-system.md` and `technical-vocabulary-for-codex.md`.
- Mapped both documents against the harness lifecycle: `AGENTS.md`, `docs/agent/README.md`, `SLICE_VALIDATION.md`, `feature_list.json`, active execution plans, `TEST_PLAN.md`, `SECURITY_CHECKLIST.md`, `QUALITY_EVIDENCE.md`, and release gates.

### Validation status
- PASS: `scripts/agent/start-session.sh` completed.
- PASS: Review remained read-only except this progress note.
- WARN: Active plan, product brief, architecture, reliability, decisions, and feature list still contain starter placeholders by design for the reusable template.
- WARN: No dev-server/browser smoke is available because this template has no configured app.

### Notes / gotchas
- The two external docs fit best as human-facing onboarding/reference material, not as more mandatory control-plane instructions in `AGENTS.md`.
- The harness already encodes most of their workflow mechanically; the docs explain the user's briefing vocabulary and operating rhythm before the harness takes over.
- The existing `.codex/config.toml` change (`max_threads` 3 to 6) was not touched or staged.

### Next steps
- If these docs should be brought into the repo, add a narrow follow-up slice that creates a concise `docs/agent` reference/onboarding guide and links it from the lifecycle router without bloating `AGENTS.md`.

## 2026-06-16 — Reviewed harness template against current skills guidance

### Goal
Assess whether the harness template is still current and worth using, with special attention to whether it is overengineered for reliable LLM use.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, latest local commit was `5508828 Record external Codex docs review`; local `main` is one commit ahead of `origin/main`.
- Dev-server smoke test: not applicable; `scripts/agent/start-session.sh` found no package/app markers and no configured startup command.
- Current branch/status: `main`; pre-existing local `.codex/config.toml` change (`max_threads` 3 -> 6) remains unstaged and unrelated.
- Subagents evaluated/used: evaluated; not used because the user asked for a review, not delegated subagent work, and current tool guidance only permits spawning subagents when explicitly requested.

### Completed
- Loaded the requested local skills: `ce-debug`, `skill-creator`, `ce-code-review`, `superpowers:writing-skills`, plus required `superpowers:test-driven-development` background.
- Checked current primary documentation for Codex skills, AGENTS.md, skill evals, OpenAI API skills, the Agent Skills spec, and Anthropic Agent Skills guidance.
- Ran `scripts/agent/start-session.sh`; preflight, hook fixtures, state-check tests, telemetry-summary tests, and security fallback checks passed with expected template/no-app warnings.
- Inspected `AGENTS.md`, `docs/agent/README.md`, `feature_list.json`, active plan template, reliability/release/quality/decision docs, hooks, state-check/release scripts, tests, and repo-local custom agents.

### Validation status
- PASS: `scripts/agent/start-session.sh` completed.
- PASS: `git fetch --tags origin` completed; local `main` is ahead of `origin/main` by one commit and behind by zero.
- WARN: The harness is current in its use of AGENTS.md, progressive disclosure, explicit gates, and eval-oriented skill guidance, but it is too heavy as a default template for every repo.
- WARN: Current Codex docs emphasize concise, one-job skills/workflows; the harness should remain a repo template/control plane, not be converted into one large skill.
- WARN: Official OpenAI materials still have some path drift around `.codex/skills` vs `.agents/skills`; current Codex customization/docs pages favor `.agents/skills`, while this local environment supports both roots.

### Notes / gotchas
- The core useful part is the small router plus scripts: `AGENTS.md`, `docs/agent/README.md`, `start-session`, `test/security/release` gates, active plan, and the completion-claim backstop.
- The risky part is the number of mandatory-seeming docs and role agents. Too many advisory rules are easy for an LLM to ignore unless a script or hook enforces them.
- Best next direction is a smaller “core harness” with optional packs for product/spec planning, subagents, security, mobile/browser QA, and skill/eval work.

### Next steps
- If revising the template, create one bounded cleanup plan that preserves the enforced gates but trims default startup/read/update requirements.

## 2026-06-16 — Planned modular harness-template update

### Goal
Use `ce-plan` to create a durable implementation plan for trimming the harness template into a smaller core with optional capability packs.

### Starting checks
- Progress notes read: yes, reviewed `PROGRESS.md`.
- Recent git log checked: yes, latest local commit was `13858c2 Record harness skills review`; local `main` was two commits ahead of `origin/main`.
- Dev-server smoke test: not applicable; `scripts/agent/start-session.sh` found no package/app markers and no configured startup command.
- Current branch/status: `main`; pre-existing local `.codex/config.toml` change (`max_threads` 3 -> 6) remains unstaged and unrelated.
- Subagents evaluated/used: evaluated; not used because current Codex subagent tooling requires explicit user authorization for delegation, and this planning task was tractable in the parent agent.

### Completed
- Loaded `ce-plan` plus the markdown rendering, plan section, synthesis, and handoff references.
- Ran `scripts/agent/start-session.sh`; preflight, hook fixtures, telemetry-summary tests, state-check tests, and security fallback checks passed with expected starter-template/no-app warnings.
- Reviewed the current router, lifecycle docs, release/state checks, hook, pack candidates, and prior review notes.
- Created `docs/plans/2026-06-16-001-refactor-modular-harness-template-plan.md` with requirements, key technical decisions, a core/pack architecture sketch, implementation units, risks, and sources.

### Validation status
- PASS: `scripts/agent/start-session.sh` completed.
- PASS: plan audit confirmed frontmatter, R/U IDs, no local absolute paths, markdown-only body, and a mermaid high-level design.
- PASS: `scripts/agent/release-check.sh` completed after plan/progress updates, with expected starter-template/no-app/gitleaks warnings.
- PASS: `git diff --check`.
- WARN: Formal `ce-doc-review mode:headless` was not invoked as a separate skill run; the plan received a direct self-review and mechanical audit.

### Notes / gotchas
- The plan intentionally keeps the Completion Claim Contract and Stop hook in core.
- The implementation should preserve the unrelated local `.codex/config.toml` change unless the user explicitly wants it committed or reverted.
- The active execution plan remains the reusable starter template; this planning artifact lives in `docs/plans/` for the future implementation pass.

### Next steps
- Review the plan and then start the implementation with `ce-work` or a normal implementation pass.

## 2026-06-16 — Trimmed harness template instruction surface

### Goal
Implement `docs/plans/2026-06-16-001-refactor-harness-template-trim-plan.md`: merge the two active-plan contracts, trim the always-loaded router, remove telemetry-summary infrastructure, and keep the completion-safety gates intact.

### Starting checks
- Progress notes read: yes.
- Recent git log checked: yes; HEAD started at `3ba3b4d Add modular harness update plan`.
- Dev-server smoke test: not applicable; this harness-template repo has no `package.json`, app markers, or configured start command.
- Current branch/status: created `codex/trim-harness-template` from `main`; preserved the pre-existing unrelated `.codex/config.toml` modification.
- Subagents evaluated/used: evaluated; not used because parser, hook, docs, and tests were tightly coupled around one schema.

### Completed
- Replaced the old File Routing Contract + Completion Claim Contract with one `## Completion Contract` schema in docs, parser constants, release-check required sections, context-pack summaries, and Stop-hook parsing.
- Updated state-check and Stop-hook tests test-first; confirmed both red before parser/hook migration, then green after migration.
- Rewrote `docs/agent/exec-plans/active/current.md` as the new starter template using the merged Completion Contract.
- Trimmed `AGENTS.md` to a 230-word router that points detailed lifecycle rules to `docs/agent/README.md`.
- Removed `scripts/agent/telemetry-summary.py` and `tests/agent/test_telemetry_summary.py`; removed active README, doctor, and test-gate references.
- Bumped `HARNESS_VERSION` to `0.2.0` and recorded the durable design decision, quality evidence, completed-plan entry, and completed implementation plan.

### Validation status
- PASS: `bash tests/hooks/run.sh` — 11 passed, 0 failed.
- PASS: `python3 tests/agent/test_state_check.py` — 10 tests OK.
- PASS: `bash scripts/agent/doctor.sh` — expected starter-template/no-app/gitleaks warnings only.
- PASS: `bash scripts/agent/test-gate.sh` — state-check tests pass; no telemetry-summary test remains.
- PASS: `bash scripts/agent/security-gate.sh` — fallback scan found no obvious credentials.
- PASS: `bash scripts/agent/preflight.sh` — expected starter-template/no-app warnings only.
- PASS: `bash scripts/agent/release-check.sh` — expected starter-template/no-app warnings only.
- PASS: temporary filled-plan fixture passed `state-check.py --release` and `release-check.sh` with the new single `## Completion Contract` schema.
- PASS: active-reference greps found no old contract names in the live router/docs/scripts/hook paths and no telemetry-summary references in README/scripts/tests.
- PASS: `git diff --check`.

### Notes / gotchas
- Historical `docs/agent/exec-plans/completed/*`, old `DECISIONS.md` entries, `FAILURE_LOG.md`, and prior quality-evidence entries intentionally retain old contract/telemetry names as archival records.
- A temp filled-plan verification attempt initially failed because the Python state-check script was invoked through `bash`; rerunning it through the executable/shebang path passed. No code change was needed.
- Browser and mobile smoke remain not applicable for this template repo because there is no app surface.

### Next steps
- If the merged Completion Contract still feels heavy in real projects, revisit the deferred risk-tiered ceremony idea from the plan.

## 2026-06-16 — Fixed Stop-hook reset-template contract false block

### Goal
Fix the Stop hook regression where a verified slice reset `docs/agent/exec-plans/active/current.md` to the starter template, then the hook blocked the final summary because the template Completion Contract fields were placeholders.

### Starting checks
- Progress notes read: yes.
- Recent git log checked: yes; latest commit was `83492db refactor: trim harness template contracts`.
- Dev-server smoke test: not applicable; this harness-template repo has no package/app markers or configured start command.
- Current branch/status: `codex/trim-harness-template`; preserved the pre-existing unrelated `.codex/config.toml` modification.
- Subagents evaluated/used: not used; this was a narrow hook regression.

### Completed
- Added a hook fixture path for `Plan status: template` with placeholder Completion Contract fields.
- Confirmed the regression failed before the hook change: full completion-style summaries were blocked after active-plan reset.
- Updated `.codex/hooks/turn_complete.py` so `Plan status: template` skips contract-field enforcement while preserving thin-summary blocking and non-template contract enforcement.

### Validation status
- PASS: RED observed with `bash tests/hooks/run.sh` before the hook change.
- PASS: `bash tests/hooks/run.sh` — 12 passed, 0 failed.
- PASS: `python3 tests/agent/test_state_check.py` — 10 tests OK.
- PASS: `bash scripts/agent/test-gate.sh`.
- PASS: `bash scripts/agent/preflight.sh` with expected starter-template/no-app warnings.
- PASS: `bash scripts/agent/security-gate.sh` with fallback scan and expected no-package warning.
- PASS: `bash scripts/agent/release-check.sh` with expected starter-template/no-app warnings.
- PASS: `git diff --check`.

### Notes / gotchas
- The hook still blocks thin completion-style messages before it checks the active plan.
- The hook still requires a real Completion Contract for non-template active plans.
- `feature_list.json` and the active plan remain in reusable-template state; this hotfix was not tracked as a product feature.

### Next steps
- None for this hook regression.

## 2026-06-24 — Built Jamal knowledge profile and corrected founder opportunity analysis

### Goal
Review Jamal-facing public surfaces, ChristianPure/Halo, local Codex memory/log evidence, and current market sources; then identify the strongest problems Jamal can solve as a solo designer-builder with reachable paying audiences.

### Starting checks
- Progress notes read: yes.
- Recent git log checked: yes; latest commit was `efdf898 fix: allow stop hook after template reset`.
- Dev-server smoke test: not applicable; this harness-template repo has no package/app markers or configured start command.
- Startup lifecycle check: `scripts/agent/start-session.sh` passed with expected no-app/no-package/starter-template warnings.
- Current branch/status: preserved the pre-existing unrelated `.codex/config.toml` modification.

### Completed
- Created the Step 1 plan: `docs/plans/2026-06-24-001-research-user-knowledge-profile-plan.md`.
- Created the Step 1 knowledge profile: `docs/research/user-profile/2026-06-24-jamal-nichols-knowledge-profile.md`.
- Created the Step 2 plan: `docs/plans/2026-06-24-002-evaluate-founder-opportunity-challenges-plan.md`.
- Discarded the first Step 2 teammode synthesis after the user flagged insufficient thinking effort.
- Reran Step 2 through corrected xhigh team research lanes and copied the verified supporting memos into `docs/research/user-profile/supporting/`.
- Created the corrected final Step 2 synthesis: `docs/research/user-profile/2026-06-24-founder-opportunity-challenges.md`.

### Validation status
- PASS: `git diff --check`.
- PASS: `scripts/agent/preflight.sh` with expected starter-template/no-app warnings.
- PASS: `scripts/agent/test-gate.sh` with expected no-package/no-pytest skips.
- PASS: `scripts/agent/security-gate.sh` with fallback secret scan and expected no-package warning.
- FAIL/CAVEAT: `scripts/agent/release-check.sh` still fails because the reusable template docs `docs/agent/PRODUCT_BRIEF.md`, `docs/agent/ARCHITECTURE.md`, `docs/agent/RELIABILITY.md`, and `docs/agent/DECISIONS.md` contain pre-existing starter placeholders. This was not part of the research slice and was left unchanged.

### Notes / gotchas
- The final recommendation is service-first: validate paid demand before building platforms, plugins, or broad apps.
- Top ranked problems: AI prototype-to-shipping reliability sprint, Halo/ChristianPure bedtime discipleship challenge, and multilingual WordPress content integrity audits.
- Public market/pricing sources were treated as current on 2026-06-24, but should be refreshed before quoting on a sales page.

### Next steps
- If acting on the analysis, run the two recommended 30-day paid tests first: AI prototype rescue and 7-night Halo/ChristianPure bedtime challenge. Keep multilingual content integrity audits as the third test or B2B fallback.

## 2026-06-24 — Corrected opportunity analysis to think beyond current product stack

### Goal
Repair the Step 2 opportunity analysis after user feedback that the prior synthesis overfit to ChristianPure, Halo, WordPress, and harness-template instead of using those as capability proof only.

### Completed
- Replaced `docs/research/user-profile/2026-06-24-founder-opportunity-challenges.md` with an outside-the-box correction.
- Re-ranked broader problem spaces around motivated buyers and paid urgency: AI-era hiring signal repair, B2B SaaS activation surgery, EAA/accessibility readiness, fractional AI design leadership, demo-to-deal narrative sprints, AI-proof career/portfolio work, trust UX, and cross-cultural market-entry UX.
- Updated the active execution plan to record the correction and the reason for it.

### Validation status
- PASS: `git diff --check`.
- PASS: `scripts/agent/preflight.sh` with expected starter-template/no-app warnings.
- PASS: `scripts/agent/test-gate.sh` with expected no-package/no-pytest skips.
- PASS: `scripts/agent/security-gate.sh` with fallback secret scan and expected no-package warning.
- FAIL/CAVEAT: `scripts/agent/release-check.sh` still fails on the same pre-existing starter-placeholder docs outside this correction.

### Notes / gotchas
- The correction deliberately downgrades Halo/ChristianPure, WordPress/content integrity, and agent reliability as top answers unless private data later proves they should move back up.
- Current products are now used as evidence of execution capability, not as the default opportunity frame.
