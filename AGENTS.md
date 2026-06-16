# AGENTS.md — Codex Harness Router

This repo uses Codex to ship bounded, verified software slices. Keep chat disposable; keep durable state in repo files.

## Use the lifecycle
For repo-state work, follow `docs/agent/README.md`. Quick chat-only answers can skip it.

## Start here
1. Read `PROGRESS.md`, recent `git log --oneline -5`, `docs/agent/CONTEXT_PACK.md` if present, `docs/agent/README.md`, `feature_list.json`, and `docs/agent/exec-plans/active/current.md`.
2. Run `scripts/agent/start-session.sh`, then check `git status --short`.
3. If the repo has an app and known start command, run the lightest app-health or smoke check.

## Work rules
Work on one feature at a time. Keep changes inside the active plan unless a blocker needs a narrow supporting fix. Do not refactor adjacent work unless the active plan names it. For hotfix interrupts, use the carve-out in `docs/agent/PLANS.md`.

Before non-trivial edits, fill the active plan's `## Completion Contract`: intended claim, falsifier, required evidence, evidence collected, evidence gap, allowed final claim, and files/gates. The contract, not chat, sets the final claim boundary.

## Verify before completion
Run trustworthy gates: `scripts/agent/preflight.sh`, `scripts/agent/test-gate.sh`, `scripts/agent/security-gate.sh`, and `scripts/agent/release-check.sh`. Browser/mobile smoke is required only when that surface exists and changed. Missing checks are caveats, not passes.

## Pause before
Production dependencies, migrations/data rewrites, auth/payments/roles/permissions, production data/secrets/deploy config/deploys, destructive git, or broad refactors outside the active plan.

## Source map
Lifecycle: `docs/agent/README.md`. Slice gate: `docs/agent/SLICE_VALIDATION.md`. Active plan: `docs/agent/exec-plans/active/current.md`. Features: `feature_list.json`. Decisions: `docs/agent/DECISIONS.md`. Architecture/reliability: `docs/agent/ARCHITECTURE.md`, `docs/agent/RELIABILITY.md`. Release/failures: `docs/agent/RELEASE_CHECKLIST.md`, `docs/agent/FAILURE_LOG.md`.
