#!/usr/bin/env bash
set -uo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
HOOKS=".codex/hooks"
FIX="tests/hooks/fixtures"
PASS=0
FAIL=0

assert_match() {
  local label="$1" output="$2" pattern="$3"
  if echo "$output" | grep -Eq "$pattern"; then
    echo "PASS: $label"
    PASS=$((PASS+1))
  else
    echo "FAIL: $label" >&2
    echo "  expected pattern: $pattern" >&2
    echo "  got: $output" >&2
    FAIL=$((FAIL+1))
  fi
}

assert_no_match() {
  local label="$1" output="$2" pattern="$3"
  if echo "$output" | grep -Eq "$pattern"; then
    echo "FAIL: $label" >&2
    echo "  unexpected pattern: $pattern" >&2
    echo "  got: $output" >&2
    FAIL=$((FAIL+1))
  else
    echo "PASS: $label"
    PASS=$((PASS+1))
  fi
}

run_hook() { python3 "$HOOKS/$1" < "$FIX/$2"; }

TMP_ROOTS=()
cleanup_tmp_roots() {
  if [ "${#TMP_ROOTS[@]}" -gt 0 ]; then
    rm -rf "${TMP_ROOTS[@]}"
  fi
}
trap cleanup_tmp_roots EXIT

make_hook_plan_root() {
  local mode="${1:-no-gap}"
  local tmp
  tmp="$(mktemp -d)"
  TMP_ROOTS+=("$tmp")
  mkdir -p "$tmp/docs/agent/exec-plans/active"

  case "$mode" in
    missing-contract)
      cat > "$tmp/docs/agent/exec-plans/active/current.md" <<'MD'
# Active Execution Plan

Plan status: passing
Feature ID: hook-test

## Slice validation
Status: pass

## File routing contract
Required files to read before editing:
- `AGENTS.md`
Allowed files to edit:
- `.codex/hooks/turn_complete.py`
Required commands to run:
- `tests/hooks/run.sh`
Docs that must be updated:
- `PROGRESS.md`
Gates not applicable, with reasons:
- Browser smoke: no app.

## Verification evidence required
- `tests/hooks/run.sh`

## Evidence log
- Hook fixture evidence.
MD
      ;;
    gap)
      cat > "$tmp/docs/agent/exec-plans/active/current.md" <<'MD'
# Active Execution Plan

Plan status: passing
Feature ID: hook-test

## Completion Contract
Intended claim: The live preview button is fixed.
Falsifier: A live wp-admin click still fails at the Preview matching posts button.
Required evidence: Browser click verification in wp-admin.
Evidence collected: Local package and PHP regression tests only.
Evidence gap: Live wp-admin click was not verified.
Allowed final claim: Local package built; live behavior not verified.
Files & gates: Required reads: hook fixture. Allowed edits: .codex/hooks/turn_complete.py. Commands run: tests/hooks/run.sh. Skipped gates: Browser smoke, because this fixture is synthetic.
MD
      ;;
    no-gap)
      cat > "$tmp/docs/agent/exec-plans/active/current.md" <<'MD'
# Active Execution Plan

Plan status: passing
Feature ID: hook-test

## Completion Contract
Intended claim: Implemented the empty state and it is ready for review.
Falsifier: Tests or browser smoke fail for the empty state at the final-answer verification boundary.
Required evidence: Passing tests and browser smoke from this turn.
Evidence collected: npm test, npm run lint, and browser smoke all passed.
Evidence gap: none
Allowed final claim: Implemented the empty state and it is ready for review.
Files & gates: Required reads: hook fixture. Allowed edits: .codex/hooks/turn_complete.py. Commands run: tests/hooks/run.sh. Skipped gates: none.
MD
      ;;
    template)
      cat > "$tmp/docs/agent/exec-plans/active/current.md" <<'MD'
# Active Execution Plan

Plan status: template
Feature ID: not tracked
Product spec: not needed
Last updated: YYYY-MM-DD

## Slice validation
Status: template
Risk level: [low | medium | high]
Notes: [Use `SLICE_VALIDATION.md`; pass means bounded enough to implement.]

## Completion Contract
Intended claim: [What the agent wants to say at the end.]
Falsifier: [What would make that claim false, and where it would show.]
Required evidence: [Evidence needed before making the intended claim.]
Evidence collected: [Evidence gathered this turn.]
Evidence gap: [Missing evidence, or none.]
Allowed final claim: [Strongest honest claim supported by the evidence.]
Files & gates: [Required reads; allowed edits; commands run; skipped gates with reasons.]

## Evidence log
- [Add dated command results, claim-boundary notes, or explicit non-applicable checks.]
MD
      ;;
    *)
      echo "unknown hook plan root mode: $mode" >&2
      exit 1
      ;;
  esac
  echo "$tmp"
}

run_hook_with_root() {
  local root="$1" hook="$2" fixture="$3"
  HARNESS_ROOT="$root" python3 "$HOOKS/$hook" < "$FIX/$fixture"
}

# hooks.json should stay quiet: no per-tool PreToolUse/PostToolUse hooks.
hook_events="$(python3 - <<'PYHOOKS'
import json
from pathlib import Path
data = json.loads(Path('.codex/hooks.json').read_text())
print('\n'.join(sorted(data.get('hooks', {}).keys())))
PYHOOKS
)"
assert_no_match "hooks.json has no PreToolUse hook" "$hook_events" '^PreToolUse$'
assert_no_match "hooks.json has no PostToolUse hook" "$hook_events" '^PostToolUse$'
assert_match "hooks.json keeps Stop completion hook" "$hook_events" '^Stop$'

# turn_complete
out="$(run_hook turn_complete.py turn_complete-thin.json)"
assert_match "turn_complete blocks thin completion" "$out" '"decision":\s*"block"'

no_gap_root="$(make_hook_plan_root no-gap)"
out="$(run_hook_with_root "$no_gap_root" turn_complete.py turn_complete-full.json)"
assert_match "turn_complete passes full completion" "$out" '"continue":\s*true'

template_root="$(make_hook_plan_root template)"
out="$(run_hook_with_root "$template_root" turn_complete.py turn_complete-full.json)"
assert_match "turn_complete allows completion summary after active plan reset to template" "$out" '"continue":\s*true'

out="$(run_hook turn_complete.py turn_complete-non-claim.json)"
assert_match "turn_complete passes non-claim message" "$out" '"continue":\s*true'

missing_contract_root="$(make_hook_plan_root missing-contract)"
out="$(run_hook_with_root "$missing_contract_root" turn_complete.py turn_complete-full.json)"
assert_match "turn_complete blocks missing completion contract" "$out" '"decision":\s*"block"'
assert_match "turn_complete missing contract explains contract gap" "$out" 'Completion Contract'

gap_root="$(make_hook_plan_root gap)"
out="$(run_hook_with_root "$gap_root" turn_complete.py turn_complete-overclaim-gap.json)"
assert_match "turn_complete blocks overclaim with evidence gap" "$out" '"decision":\s*"block"'
assert_match "turn_complete overclaim explains allowed final claim" "$out" 'Allowed final claim'

out="$(run_hook_with_root "$gap_root" turn_complete.py turn_complete-honest-gap.json)"
assert_match "turn_complete passes honest downgraded claim" "$out" '"continue":\s*true'

echo
echo "Hook tests: $PASS passed, $FAIL failed"
exit "$FAIL"
