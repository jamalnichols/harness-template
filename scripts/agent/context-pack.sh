#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$ROOT"
OUT="docs/agent/CONTEXT_PACK.md"
mkdir -p "$(dirname "$OUT")"
branch="not a git repo"
commits="not a git repo"
status="not a git repo"
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  branch="$(git branch --show-current 2>/dev/null || echo detached)"
  commits="$(git log --oneline -5 2>/dev/null || true)"
  status="$(git status --short 2>/dev/null || true)"
fi
feature_state="$(python3 - <<'PYFEATURE'
from pathlib import Path
import json
path = Path('feature_list.json')
if not path.exists():
    print('[No feature_list.json found]')
    raise SystemExit
try:
    data = json.loads(path.read_text())
except Exception as exc:
    print(f'[feature_list.json parse failed: {exc}]')
    raise SystemExit
features = data.get('features') or []
active_id = data.get('active_feature_id')
print(f"Project: {data.get('project', '[unset]')}")
print(f"Active feature: {active_id or '[none]'}")
for feature in features[:8]:
    if not isinstance(feature, dict):
        continue
    marker = '*' if feature.get('id') == active_id or feature.get('status') == 'in_progress' else '-'
    print(f"{marker} {feature.get('id', '[no-id]')} [{feature.get('status', 'unknown')}] {feature.get('title', '[untitled]')}")
PYFEATURE
)"
plan_summary="$(python3 - <<'PYPLAN'
from pathlib import Path
import re
path = Path('docs/agent/exec-plans/active/current.md')
if not path.exists():
    print('[No active execution plan found]')
    raise SystemExit
text = path.read_text()
for key in ('Plan status', 'Feature ID', 'Product spec', 'Last updated'):
    m = re.search(rf'^{re.escape(key)}:\s*(.+)$', text, re.M)
    print(f'{key}: {m.group(1).strip() if m else "[missing]"}')
for section in ('Slice validation', 'User problem', 'Desired behavior', 'Scope', 'Risks and pause conditions', 'File routing contract', 'Subagent plan', 'Decision log impact', 'Verification evidence required', 'Evidence log'):
    m = re.search(rf'^## {re.escape(section)}\s*(.*?)(?:\n## |\Z)', text, re.M | re.S)
    body = ' '.join((m.group(1).strip() if m else '[missing]').split())
    if len(body) > 700:
        body = body[:700] + '...'
    print(f'\n{section}:\n{body}')
PYPLAN
)"
product_spec="$(python3 - <<'PYPROD'
from pathlib import Path
import re
plan = Path('docs/agent/exec-plans/active/current.md')
if not plan.exists():
    print('[No active plan]')
    raise SystemExit
m = re.search(r'^Product spec:\s*(.+)$', plan.read_text(), re.M)
spec = (m.group(1).strip() if m else 'not needed')
print(spec)
if spec and spec not in {'not needed', 'not tracked', 'none', 'n/a'}:
    path = Path(spec)
    if path.exists():
        print(path.read_text()[:1500])
    else:
        print('[Linked product spec path not found]')
PYPROD
)"
touched=""
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  touched="$( { git diff --name-only 2>/dev/null; git diff --name-only --cached 2>/dev/null; git diff --name-only HEAD~1 HEAD 2>/dev/null; git ls-files --others --exclude-standard 2>/dev/null; } | sort -u)"
fi
include_frontend=1
include_reliability=1
splice_reason="no git history available; including reliability and frontend by default"
if [[ -n "$touched" ]]; then
  include_frontend=0
  include_reliability=0
  splice_reason="path-based splicing applied to recent diff"
  if echo "$touched" | grep -Eiq '\.(tsx?|jsx?|css|scss|sass|less|html|svg|vue|svelte|astro)$|(^|/)(app|pages|components|ui|frontend|src/components|src/pages|src/app|public|assets)(/|$)|(^|/)(tailwind\.config|postcss\.config|next\.config|vite\.config|expo\.config|app\.json)\.(js|ts|mjs|cjs)?($|\.)'; then
    include_frontend=1
  fi
  if echo "$touched" | grep -Eiq '(^|/)(server|api|backend|workers|services|migrations|infra|deploy|config|scripts|.codex|.github)(/|$)|\.(yml|yaml|toml|env|sh|py|sql)$|(^|/)(Dockerfile|docker-compose|init\.sh|package-lock\.json|requirements\.txt|pyproject\.toml|go\.mod|Cargo\.toml)($|\.)'; then
    include_reliability=1
  fi
fi
if [[ "$include_reliability" -eq 1 ]]; then
  reliability="$(sed -n '1,160p' docs/agent/RELIABILITY.md 2>/dev/null || echo '[No RELIABILITY.md found]')"
else
  reliability="(skipped — no reliability-relevant paths in recent diff)"
fi
if [[ "$include_frontend" -eq 1 ]]; then
  frontend="$(sed -n '1,140p' docs/agent/FRONTEND.md 2>/dev/null || echo '[No FRONTEND.md found]')"
else
  frontend="(skipped — no frontend-relevant paths in recent diff)"
fi
slice_policy="$(sed -n '1,180p' docs/agent/SLICE_VALIDATION.md 2>/dev/null || echo '[No SLICE_VALIDATION.md found]')"
decisions="$(tail -120 docs/agent/DECISIONS.md 2>/dev/null || echo '[No DECISIONS.md found]')"
failures="$(tail -80 docs/agent/FAILURE_LOG.md 2>/dev/null || echo '[No FAILURE_LOG.md found]')"
cat > "$OUT" <<EOFOUT
# Context Pack

Generated: $(date '+%Y-%m-%d %H:%M:%S')

## Current branch and recent commits

Branch: \`$branch\`

\`\`\`text
$commits
\`\`\`

## Working tree

\`\`\`text
${status:-clean}
\`\`\`

## Active feature

\`\`\`text
$feature_state
\`\`\`

## Active execution plan

\`\`\`text
$plan_summary
\`\`\`

## Linked product spec

\`\`\`text
$product_spec
\`\`\`

## Slice validation rules

$slice_policy

## Recent durable decisions

$decisions

## Reliability constraints
_Splicing: ${splice_reason}_

$reliability

## Frontend constraints
_Splicing: ${splice_reason}_

$frontend

## Known failures

$failures

## Next action
- Validate/refine the request against \`docs/agent/SLICE_VALIDATION.md\`.
- Customize the active execution plan for the smallest verified slice.
- Record the subagent decision and decision-log impact in the active plan.
- Run \`scripts/agent/preflight.sh\` before editing.
- Run \`scripts/agent/release-check.sh\` before claiming completion.

## Inspect first
- docs/agent/README.md
- feature_list.json
- docs/agent/exec-plans/active/current.md
- docs/agent/SLICE_VALIDATION.md
- docs/agent/DECISIONS.md
- docs/agent/PRODUCT_BRIEF.md
- docs/agent/ARCHITECTURE.md
- docs/agent/RELIABILITY.md
- docs/agent/FAILURE_LOG.md
EOFOUT
echo "Updated $OUT"
