# Failure Log

Append failed gates, regressions, root causes, fixes, and prevention notes. Do not delete history casually.

## Debugging protocol

For real failures, do not patch before root-cause evidence. Capture:
- symptom and reproduction
- command/log/screenshot evidence
- hypotheses considered
- actual root cause
- fix applied
- prevention added

False positives should be explicitly marked as false positives with the reason and any hook/checklist adjustment.

## Template

### YYYY-MM-DD HH:MM — [Failure]

**Failed command/check**:
```sh
[command]
```

**Error summary**:
[What failed.]

**Suspected cause**:
[Initial hypothesis.]

**Actual fix**:
[What changed.]

**Prevention added**:
[Test, checklist, script, or rule.]

### 2026-04-29 14:16 — pytest

**Failed command/check**:
```sh
pytest
```

**Error summary**:
Exited with status 5.

**Suspected cause**:
[Fill in after investigation.]

**Actual fix**:
[Pending]

**Prevention added**:
[Pending]

### 2026-04-29 15:04 — Expected TDD red: telemetry summary tests failed before implementation

**Failed command/check**:
```sh
python3 tests/agent/test_telemetry_summary.py
```

**Error summary**:
The new fixture-based tests failed because `scripts/agent/telemetry-summary.py` did not exist yet. This was the required RED step before implementation.

**Suspected cause**:
Intentional TDD ordering: tests were written before production code.

**Actual fix**:
Added `scripts/agent/telemetry-summary.py`; the same tests now pass.

**Prevention added**:
Wired `python3 tests/agent/test_telemetry_summary.py` into `scripts/agent/test-gate.sh` so this utility keeps coverage in the harness gate.

### 2026-04-29 15:08 — False positive: telemetry summary quoted an earlier failure

**Failed command/check**:
```sh
scripts/agent/test-gate.sh; scripts/agent/telemetry-summary.py --cwd /Users/user/Desktop/VSCode/harness-template --max-items 4
```

**Error summary**:
The command exited successfully, but `post_tool.py` scanned the whole compound command output and treated the telemetry summary's historical `Failed commands` section as a new gate failure.

**Suspected cause**:
`post_tool.py` searched successful gate output for broad failure words without stripping diagnostic summaries that quote older failures.

**Actual fix**:
Updated `.codex/hooks/post_tool.py` to strip `Codex telemetry summary` sections before applying gate-failure text heuristics.

**Prevention added**:
Added a hook fixture case in `tests/hooks/run.sh` proving a successful gate followed by telemetry summary text does not append `FAILURE_LOG.md` or `QUALITY_EVIDENCE.md`.
