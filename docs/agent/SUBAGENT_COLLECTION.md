# Custom Codex Subagent Collection

This repo uses the canonical solo-builder Codex subagent collection for web/mobile app work.

The goal is not to run more agents. The goal is to reduce rework, bugs, security misses, and context drift by giving Codex narrow roles, durable artifacts, and deterministic gates.

## Scope model

- Global source of truth: `~/.codex/agents/`
- Repo-local snapshot/override: `.codex/agents/`
- Template snapshot for new app repos: this template’s `.codex/agents/`

Prefer the global agents for day-to-day work. Keep repo-local agents only as a portable snapshot or when a repo needs a deliberate override.

Refresh repo-local snapshots with:

```sh
scripts/agent/sync-global-agents.sh
```


## Invocation decision

Default to parent Codex. Use subagents only when they reduce risk, context load, or verification uncertainty. Record the decision in `docs/agent/exec-plans/active/current.md`.

| Situation | Default decision | Recommended role |
| --- | --- | --- |
| Tiny copy, comment, formatting, or one-line obvious fix | No subagent | Parent Codex only |
| Unfamiliar or multi-file architecture | Use read-only mapping | `codebase-cartographer` |
| Product behavior, UX flow, or user outcome is ambiguous/consequential | Use product/UX review | `product-intake`, then `ux-reviewer` if UI changes |
| Current API, framework, platform, or library behavior matters | Verify docs first | `docs-verifier` |
| Work needs multi-step sequencing, rollback, or risk boundaries | Plan before edits | `plan-architect` |
| One bounded implementation slice is decision-complete and has disjoint write scope | Optional write agent | `feature-worker` |
| Regression coverage is missing or risky | Add tests separately | `test-builder` |
| Browser-visible behavior changed | Verify in browser | `browser-qa` |
| Mobile/native/responsive platform behavior changed | Verify on platform | `mobile-qa` |
| Auth, payments, permissions, secrets, uploads, dependencies, deploy, or user data changed | Security review required | `security-reviewer` |
| Meaningful work is ready for commit/share/done claim | Final release review | `ship-reviewer` or parent Codex checklist |

Do not delegate the immediate blocking step if parent Codex needs the answer before doing anything useful. Do not run multiple write agents on overlapping files. Parent Codex integrates all results and remains accountable for the final diff, verification evidence, progress note, and commit.

## Canonical agents

| Agent | Mode | Use when | Output focus |
| --- | --- | --- | --- |
| `product-intake` | read-only | Product/UX behavior is ambiguous or consequential | People problem, evidence, success/counter-metric, options, edge states |
| `codebase-cartographer` | read-only | Work touches several files or unfamiliar architecture | Relevant files, data flow, tests, coupling, boundaries |
| `docs-verifier` | read-only | Current API/framework/platform behavior matters | Verified docs, version caveats, source links |
| `plan-architect` | read-only | Work needs a decision-complete implementation plan | Slices, scope, acceptance criteria, verification, rollback |
| `feature-worker` | workspace-write | One bounded implementation slice is ready | Changed files, behavior, tests, commands, blockers |
| `test-builder` | workspace-write | Behavior needs test coverage or regression proof | Tests added, scenarios covered/not covered, failures |
| `implementation-reviewer` | read-only | A slice is implemented and needs code-level review | Correctness, maintainability, regression risk, test gaps |
| `ux-reviewer` | read-only | User-facing behavior, flow, copy, or UI states changed | User outcome, state coverage, accessibility/mobile notes |
| `browser-qa` | read-only | User-facing browser behavior changed | Flows, viewport/device, pass/fail evidence, screenshots/logs |
| `mobile-qa` | read-only | Mobile or hybrid app behavior changed | Platform, flows, device risks, suggested fixes |
| `security-reviewer` | read-only | Auth, payments, user data, secrets, uploads, dependencies, or deploy config changed | Severity-ranked findings and release blockers |
| `ship-reviewer` | read-only | Before commit, preview deploy, production deploy, or “done” message | Diff-to-plan, verification evidence, risks, commit readiness |

## Recommended workflows

### Small fix

```text
parent Codex
→ optional codebase-cartographer
→ direct edit or feature-worker
→ test-builder if regression risk exists
→ implementation-reviewer if code risk exists
→ ship-reviewer
```

### Product feature

```text
product-intake
→ codebase-cartographer
→ docs-verifier if APIs/libs/platform behavior matter
→ plan-architect
→ feature-worker
→ test-builder
→ implementation-reviewer + ux-reviewer
→ browser-qa/mobile-qa
→ ship-reviewer
```

### Security-sensitive work

```text
product-intake
→ codebase-cartographer
→ docs-verifier
→ plan-architect
→ feature-worker
→ test-builder
→ implementation-reviewer
→ security-reviewer
→ browser/mobile QA
→ ship-reviewer
```

### Long autonomous run

```text
product-intake
→ codebase-cartographer + docs-verifier
→ plan-architect
→ parent refreshes the active exec plan + CONTEXT_PACK.md
→ feature-worker handles one slice
→ test-builder verifies that slice
→ implementation-reviewer + ux-reviewer review the slice
→ QA/security review
→ parent updates PROGRESS.md + FAILURE_LOG.md
→ repeat next slice
```

Never ask one write-enabled agent to “build the app.” Use small verified slices.

## Hooks

Project hooks are enabled in `.codex/config.toml` and wired in `.codex/hooks.json`.

They now provide one completion-time guardrail:

- `turn_complete.py` nudges Codex to include changed files, verification, risks, progress-note status, and active plan/feature state before calling work complete.

PreToolUse and PostToolUse are intentionally not registered in this template. Dangerous-command blocking and after-every-tool validation were too noisy for the workflow; meaningful validation belongs in explicit gates (`test-gate.sh`, `security-gate.sh`, `release-check.sh`) and the Stop completion hook.

Important portability note: hooks assume repo-local files such as `PROGRESS.md` and `docs/agent/*`. Do not copy them into global hooks without a global-safe wrapper.

## Validation commands

Run the full local harness check:

```sh
scripts/agent/preflight.sh
```

Run static harness validation only:

```sh
scripts/agent/doctor.sh
```

Run optional browser/mobile smokes:

```sh
scripts/agent/smoke-browser.sh <url>
scripts/agent/smoke-mobile.sh
```

## Confidence policy

This collection is useful but should keep proving itself on real tasks.

Track pilot evidence in `docs/agent/PILOT_SCORECARD.md`.

Confidence moves toward 0.95 only after the collection shows:

- fewer follow-up prompts,
- fewer unscoped edits,
- real bugs caught by tests/QA/security agents,
- hooks catching unsafe or incomplete behavior,
- tolerable overhead for medium/large work.
