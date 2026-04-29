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
