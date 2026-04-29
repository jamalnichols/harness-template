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
