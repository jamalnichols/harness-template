# Agent Artifact Lifecycle

This folder is not magic. Codex understands these files only because `AGENTS.md`,
this router, the generated context pack, scripts, and hooks tell it when to use
them.

Use this file as the first stop after `AGENTS.md` when you are unsure which
`docs/agent` artifact to read or update.

## Default lifecycle

### 1. Start of meaningful work

Meaningful work means any task where Codex may change repo state, rely on
current repo state, or make a claim that depends on current repo state. This
includes implementation, debugging, repo-specific explanation, script/hook/config
changes, planning a non-trivial slice, reviewing current wiring, preparing a
commit/PR/deploy/handoff, or resuming after context may be stale.

Quick chat-only answers can skip the full startup path when they do not require
current repo inspection, file changes, commands, or verification. When unsure,
treat the task as meaningful work.

Read:

- `PROGRESS.md`
- recent `git log --oneline -5`
- `docs/agent/CONTEXT_PACK.md` if present
- `feature_list.json`
- `docs/agent/exec-plans/active/current.md`
- this file

Then run `scripts/agent/start-session.sh` and check `git status --short`.

Write nothing yet unless the startup checks reveal a real failure that needs to
be recorded.

### 2. Before non-trivial implementation

Read:

- `docs/agent/SLICE_VALIDATION.md`
- `docs/agent/PRODUCT_BRIEF.md`
- `docs/agent/ARCHITECTURE.md`
- `docs/agent/RELIABILITY.md`
- `docs/agent/SUBAGENT_COLLECTION.md` if delegation might reduce risk
- `docs/agent/FRONTEND.md` for UI, browser, mobile, copy, or design work
- `docs/agent/SECURITY_CHECKLIST.md` for auth, payments, uploads, user data,
  admin, secrets, permissions, dependencies, or deployment changes

Write:

- `docs/agent/exec-plans/active/current.md` with the smallest verified slice
  and its Completion Contract
- `feature_list.json` when the work maps to a tracked feature
- `docs/agent/product-specs/` only when durable product behavior changes

### Completion Contract schema

`docs/agent/exec-plans/active/current.md` has one parseable
`## Completion Contract` section. It is the source of truth for what the agent
intends to claim, what would falsify that claim, what evidence is required, and
which files/gates bound the work.

Required fields:

- `Intended claim`
- `Falsifier`
- `Required evidence`
- `Evidence collected`
- `Evidence gap`
- `Allowed final claim`
- `Files & gates`

`Files & gates` must name required reads, allowed edits, commands run, and
skipped gates with reasons. `Intended claim` and `Allowed final claim` stay
separate so the release gate and Stop hook can force a narrower claim when
evidence is missing.

Do not edit broad architecture, decision, quality, or failure docs just because
you opened them. Update them only when the rules below say to.

### 3. During implementation

Read the narrow docs that match the surface being changed:

- system boundaries and commands: `docs/agent/ARCHITECTURE.md`
- startup, golden paths, runtime checks: `docs/agent/RELIABILITY.md`
- UI behavior: `docs/agent/FRONTEND.md`
- security-sensitive work: `docs/agent/SECURITY_CHECKLIST.md`
- testing discipline: `docs/agent/ENGINEERING_GATES.md` and `docs/agent/TEST_PLAN.md`

Write:

- `docs/agent/FAILURE_LOG.md` for failed gates, regressions, root causes, and
  prevention notes that future agents must know
- `docs/agent/exec-plans/active/current.md` evidence log as verification
  accumulates
- `docs/agent/exec-plans/tech-debt-tracker.md` for deferred work that is
  explicitly outside the active slice

### 4. Before claiming completion

Read:

- `docs/agent/RELEASE_CHECKLIST.md`
- `docs/agent/EVALUATION_CHECKLIST.md` for meaningful slices
- `docs/agent/exec-plans/active/current.md`
- `docs/agent/QUALITY_EVIDENCE.md` if product, architecture, reliability, or
  security risk changed

Run the smallest trustworthy gates, usually:

```sh
scripts/agent/preflight.sh
scripts/agent/test-gate.sh
scripts/agent/security-gate.sh
scripts/agent/release-check.sh
```

Choose evidence from the same boundary where the completion claim could be
false. A UI claim may need a browser boundary; a CLI claim may need a command
boundary. The harness does not encode a per-surface matrix. It requires the
agent to name the boundary and keep the final claim within the evidence.

Write:

- final evidence in `docs/agent/exec-plans/active/current.md`
- the final Completion Contract values, especially `Evidence collected`,
  `Evidence gap`, `Allowed final claim`, and `Files & gates`
- `docs/agent/DECISIONS.md` only when the active plan says a durable decision changed
- `docs/agent/QUALITY_EVIDENCE.md` only when risk or confidence materially changed
- `PROGRESS.md` with what changed, what passed, caveats, and next steps
- `feature_list.json` status/evidence when the work maps to a feature

### 5. After a verified slice is committed

Write:

- `docs/agent/exec-plans/completed/index.md` with a short record
- a completed plan under `docs/agent/exec-plans/completed/` when the plan has
  useful details worth preserving
- reset `docs/agent/exec-plans/active/current.md` to the starter template

Then regenerate the context pack when useful:

```sh
scripts/agent/context-pack.sh
```

## File-by-file routing

| File | Read when | Write when |
| --- | --- | --- |
| `CONTEXT_PACK.md` | Restarting or compressing repo state | Generated by `scripts/agent/context-pack.sh` |
| `PRODUCT_BRIEF.md` | Product behavior, copy, flows, success metrics | The product baseline changes |
| `product-specs/` | Durable product behavior is relevant | A slice creates or changes durable behavior |
| `SLICE_VALIDATION.md` | Before non-trivial work | Rarely; only policy changes |
| `exec-plans/active/current.md` | Every meaningful session | Before implementation, during evidence capture, before completion |
| `PLANS.md` | Planning, hotfixes, lifecycle questions | Plan policy changes |
| `exec-plans/completed/` | Understanding shipped history | A verified slice is committed |
| `tech-debt-tracker.md` | Checking deferred work | Work is intentionally deferred out of scope |
| `DECISIONS.md` | Preserving durable choices | A future agent must not re-litigate a choice |
| `ARCHITECTURE.md` | System boundaries, stack, commands, data flow | Durable architecture or commands change |
| `RELIABILITY.md` | Startup path, golden paths, runtime signals | Reliability paths or known weak checks change |
| `FRONTEND.md` | UI, browser, mobile, copy, design-system work | Durable UI rules or risks change |
| `SECURITY_CHECKLIST.md` | Sensitive surfaces | Security findings or required checks change |
| `SUBAGENT_COLLECTION.md` | Deciding whether to delegate | Agent routing policy changes |
| `ENGINEERING_GATES.md` | Debugging, regression, verification discipline | Gate policy changes |
| `TEST_PLAN.md` | Choosing automated/manual checks | Test strategy changes |
| `FAILURE_LOG.md` | Known failures and prevention notes | A gate/regression/root cause matters later |
| `QUALITY_EVIDENCE.md` | Risk and evidence history | Product/codebase risk or confidence changes |
| `RELEASE_CHECKLIST.md` | Before commit, preview, deploy, or done message | Release policy changes |

If two files seem relevant, prefer the narrowest one. The active plan is the
current mission; durable docs are for facts future agents must preserve.
For non-template work, release checks should fail if the active plan does not
contain a filled Completion Contract and real verification evidence.
