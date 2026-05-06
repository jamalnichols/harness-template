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

### 2026-05-06 17:14 — Expected TDD red: claim/evidence state-check tests

**Failed command/check**:
```sh
python3 tests/agent/test_state_check.py
```

**Error summary**:
The new release-mode tests failed because `scripts/agent/state-check.py` did not yet require or validate the Completion Claim Contract.

**Suspected cause**:
Intentional TDD ordering: tests were added before the release enforcement existed.

**Actual fix**:
Added Completion Claim Contract parsing and release-mode validation for missing fields, placeholder fields, real evidence, and open evidence gaps that are not reflected in a narrower allowed final claim.

**Prevention added**:
`python3 tests/agent/test_state_check.py` now covers missing contracts, placeholder contracts, no-gap success, overclaim failure with an evidence gap, and narrowed-claim success.

### 2026-05-06 17:17 — Expected TDD red: completion Stop-hook fixtures

**Failed command/check**:
```sh
tests/hooks/run.sh
```

**Error summary**:
New fixtures for missing Completion Claim Contract and evidence-gap overclaims failed because `.codex/hooks/turn_complete.py` only checked generic completion signals and did not read the active plan.

**Suspected cause**:
Intentional TDD ordering: hook fixtures were added before Stop-hook claim/evidence enforcement existed.

**Actual fix**:
Updated the Stop hook to parse the active plan's Completion Claim Contract for completion/fix/ready claims, require real contract fields, and require the final answer to communicate the allowed final claim or evidence gap when a gap is open.

**Prevention added**:
`tests/hooks/run.sh` now covers thin completion blocking, matching no-gap completion passing, missing-contract blocking, evidence-gap overclaim blocking, and honest downgraded-claim passing.
