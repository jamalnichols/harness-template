# Decisions

Log durable product and technical decisions. Append entries; do not delete history casually.

## When to update

Update this file when a slice chooses a direction future agents should preserve, including:

- product behavior that should remain true across future work,
- architecture boundaries, storage models, API contracts, or dependency choices,
- security, privacy, auth, permission, payment, or deployment policy,
- intentional tradeoffs, deferrals, or rejected alternatives that will otherwise be rediscovered.

Do not update it for routine implementation details, temporary debugging notes, or tiny copy/style edits. Record the decision impact in `docs/agent/exec-plans/active/current.md`.

## Template

### YYYY-MM-DD — [Decision]

**Context**: [Why this decision came up.]

**Decision**: [What we chose.]

**Alternatives considered**:
- [Option]

**Consequences**:
- [Tradeoff]

**Related evidence**: [Active plan, issue, PR, command, or verification note.]

### 2026-04-29 — Local telemetry summary over raw trace browsing

**Context**: Raw LangSmith/Codex hook traces were capturing useful events, but the visible stream was too noisy for live building/debugging because it mostly showed repeated `PreToolUse` and `PostToolUse` rows.

**Decision**: Add `scripts/agent/telemetry-summary.py` as a read-only, dependency-free local command that summarizes redacted JSONL spool files from `~/.codex/langsmith-spool/`.

**Alternatives considered**:
- Use LangSmith Cloud directly: useful for trace storage, but too low-signal in the current raw view and requires API-key/upload setup.
- Add an LLM summary layer immediately: potentially nicer prose, but less deterministic and unnecessary before a stable local parser exists.
- Keep raw JSONL only: preserves data, but leaves too much reconstruction work during debugging.

**Consequences**:
- Agents and humans get a quick operational summary without cloud upload.
- The parser remains conservative: it detects strong failure signals and completion markers, but does not pretend to understand every possible shell output.
- Future improvements can add an optional `--explain` mode after deterministic summaries prove useful.

**Related evidence**: `docs/agent/exec-plans/active/current.md`, `tests/agent/test_telemetry_summary.py`, `scripts/agent/test-gate.sh`.


### 2026-04-29 — Prefer quiet completion hooks over per-tool hooks

**Context**: PreToolUse/PostToolUse hook rows were cluttering the Codex UI, and the user did not want hard safety brakes around commands. PostToolUse failure logging had already produced false positives.

**Decision**: Remove repo-local PreToolUse and PostToolUse hooks from the harness template, and remove global LangSmith PreToolUse/PostToolUse telemetry on this machine. Keep validation in the Stop completion hook plus explicit gates (`test-gate.sh`, `security-gate.sh`, `release-check.sh`).

**Alternatives considered**:
- Keep PreToolUse safety blocking: safer for destructive commands, but explicitly not wanted by the user.
- Keep PostToolUse failure logging: catches some failed gates, but runs after every tool and is noisy/false-positive prone.
- Add more PostToolUse validation for complicated tasks: unnecessary because completion validation already exists in `turn_complete.py`, `AGENTS.md` done criteria, and release gates.

**Consequences**:
- Codex UI should be much quieter because per-tool hook events are gone.
- Dangerous commands are no longer blocked by hooks; agents must rely on instructions, explicit gates, and user judgment.
- Future local telemetry summaries may have less command-level detail unless per-tool telemetry is re-enabled temporarily.

**Related evidence**: `docs/agent/exec-plans/completed/2026-04-29-quiet-hooks.md`, `tests/hooks/run.sh`.

### 2026-04-29 — Use start-session for recurring harness startup

**Context**: The harness asked Codex to run `./init.sh` at the start of every meaningful session, but the user correctly pointed out that `init` implies a one-time clone/bootstrap step. The harness is still under construction and has no downstream consumers, so a breaking cleanup is acceptable.

**Decision**: The canonical recurring startup command is `scripts/agent/start-session.sh`. Remove the root `init.sh` entrypoint from the template and route AGENTS/docs/gates to the new command.

**Alternatives considered**:
- Keep `init.sh`: preserves a familiar bootstrap name, but keeps confusing semantics.
- Keep `init.sh` as a wrapper: useful for downstream compatibility, but unnecessary before the template has consumers.
- Split into separate bootstrap and session scripts now: cleaner eventually, but no one-time bootstrap behavior currently exists beyond copy/sync/start checks.

**Consequences**:
- Startup language now matches behavior: a repeatable session health check, not one-time initialization.
- New template copies run `scripts/agent/start-session.sh` after `sync-global-agents.sh`.
- Future true bootstrap work can add a separate command if the template needs destructive or expensive first-time setup.

**Related evidence**: `docs/agent/exec-plans/completed/2026-04-29-start-session-command.md`, `scripts/agent/start-session.sh`, `scripts/agent/release-check.sh`.

### 2026-05-04 — Define meaningful work for startup checks

**Context**: The harness told agents to run startup checks at the start of “meaningful work,” but the term was ambiguous. Ambiguity made it easier for agents to skip startup, state, or verification steps during repo-specific tasks.

**Decision**: Define meaningful work as any task where Codex may change repo state, rely on current repo state, or make a claim that depends on current repo state. Quick chat-only answers can skip the full startup path only when they do not require current repo inspection, file changes, commands, or verification. When unsure, agents should treat the task as meaningful work.

**Alternatives considered**:
- Leave the phrase informal: shorter, but preserves ambiguity across agents.
- Require startup on every user prompt: safer, but too noisy for simple follow-up questions.
- Make a hook force startup every time: more deterministic, but reintroduces automation friction before the process wording is proven.

**Consequences**:
- Agents get a clearer threshold for when to run `scripts/agent/start-session.sh` and inspect harness state.
- Simple explanatory turns remain lightweight.
- Stronger mechanical enforcement remains a separate future slice if instruction-driven behavior proves insufficient.

**Related evidence**: `docs/agent/exec-plans/completed/2026-05-04-meaningful-work-definition.md`, `AGENTS.md`, `docs/agent/README.md`.

### 2026-05-04 — Enforce active-plan file routing contract

**Context**: The harness already routed agents through `AGENTS.md`, `docs/agent/README.md`, and the active execution plan, but a customized slice could still omit the exact files to read, files allowed to edit, commands to run, docs to update, or skipped gates with reasons.

**Decision**: Treat the active plan's file-routing contract as required release evidence for non-template work. `AGENTS.md` stays compact, `docs/agent/README.md` remains the detailed lifecycle manual, and `scripts/agent/state-check.py --release` fails customized plans with missing or placeholder contract fields.

**Alternatives considered**:
- Duplicate the full file-by-file table in `AGENTS.md`: more visible, but bloats the router and increases drift from `docs/agent/README.md`.
- Reintroduce PreToolUse/PostToolUse hooks: more interruptive, but noisier and contrary to the quiet-hook posture.
- Keep the contract advisory only: lower friction, but does not solve the user's concern that agents may skip required lifecycle files.

**Consequences**:
- Non-template active plans must name required reads, allowed edits, required commands, required doc updates, and skipped gates with reasons before release can pass.
- Template/starter plans still warn instead of failing, preserving copyability of the reusable harness template.
- The Stop hook remains a backstop; release/state gates carry the main enforcement.

**Related evidence**: `tests/agent/test_state_check.py`, `scripts/agent/state-check.py`, `scripts/agent/release-check.sh`, `docs/agent/exec-plans/completed/2026-05-04-file-routing-contract.md`.

### 2026-05-06 — Enforce claim-to-evidence alignment at completion

**Context**: A harness-guided agent can still overclaim if it runs adjacent tests but does not verify the exact boundary where the user's reported problem could fail. Encoding every surface as a special case would make the harness brittle.

**Decision**: Add a Completion Claim Contract to the active plan and enforce it in release checks and the quiet Stop hook. The contract names the intended claim, falsifier, claim boundary, required evidence, evidence collected, evidence gap, and allowed final claim. If evidence is missing, the final answer must communicate the downgraded claim instead of saying the stronger claim is done.

**Alternatives considered**:
- Per-surface verification matrix: more explicit, but brittle and turns the harness back into case-by-case rule programming.
- Advisory docs only: lower friction, but does not prevent false completion claims.
- Per-tool hooks: more interruptive and contrary to the quiet-hook posture.

**Consequences**:
- Non-template release checks fail when the Completion Claim Contract is missing or placeholder-filled.
- The Stop hook blocks completion/fix/ready claims that lack a real contract, and blocks overclaims when the active plan records an evidence gap.
- Template starter plans still warn instead of failing so the reusable harness remains copyable.

**Related evidence**: `tests/agent/test_state_check.py`, `tests/hooks/run.sh`, `scripts/agent/state-check.py`, `.codex/hooks/turn_complete.py`.

### 2026-06-16 — Merge completion contracts and trim the harness router

**Context**: The harness had two overlapping active-plan contracts, repeated startup instructions, and a telemetry summary utility wired into core gates despite this template having no app project yet.

**Decision**: Replace the File Routing Contract and Completion Claim Contract with one `## Completion Contract` schema: intended claim, falsifier, required evidence, evidence collected, evidence gap, allowed final claim, and files/gates. Keep `AGENTS.md` as a lean router, and remove `telemetry-summary.py` from the core harness.

**Alternatives considered**:
- Keep both contracts and only edit prose: safer mechanically, but leaves the duplicated ceremony in place.
- Aggressively consolidate the whole `docs/agent` folder: bigger cleanup, but too much churn for this slice.
- Keep telemetry summary as optional core infrastructure: useful historically, but not worth a 579-line script in a blank template.

**Consequences**:
- Non-template plans now use one parseable contract section; old two-section plans fail release checks instead of silently passing.
- The Stop hook still blocks thin completion claims and overclaims with open evidence gaps.
- The always-loaded router is much shorter; detailed lifecycle rules live in `docs/agent/README.md`.
- Historical plans and decision entries keep their original names; this entry supersedes them for new work.

**Related evidence**: `docs/plans/2026-06-16-001-refactor-harness-template-trim-plan.md`, `tests/agent/test_state_check.py`, `tests/hooks/run.sh`, `scripts/agent/release-check.sh`.
