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
