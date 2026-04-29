#!/usr/bin/env bash
set -euo pipefail
ROOT="${HARNESS_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
GLOBAL_DIR="${GLOBAL_AGENT_DIR:-$HOME/.codex/agents}"
cd "$ROOT"
CANONICAL_AGENTS=(
  product-intake
  codebase-cartographer
  docs-verifier
  plan-architect
  feature-worker
  test-builder
  implementation-reviewer
  ux-reviewer
  browser-qa
  mobile-qa
  security-reviewer
  ship-reviewer
)

sync_dir() {
  local target="$1"
  mkdir -p "$target"
  find "$target" -maxdepth 1 -type f -name '*.toml' -delete
  for agent in "${CANONICAL_AGENTS[@]}"; do
    local src="$GLOBAL_DIR/$agent.toml"
    if [[ ! -f "$src" ]]; then
      echo "Missing global agent: $src" >&2
      exit 1
    fi
    cp "$src" "$target/$agent.toml"
  done
  echo "Synced ${#CANONICAL_AGENTS[@]} agents to $target"
}

sync_dir "$ROOT/.codex/agents"
if [[ -d "$ROOT/harness-template" ]]; then
  sync_dir "$ROOT/harness-template/.codex/agents"
fi

python3 - <<'PY'
from pathlib import Path
import os, tomllib
root = Path(os.environ.get('HARNESS_ROOT') or os.getcwd())
for rel in ['.codex/agents', 'harness-template/.codex/agents']:
    path = root / rel
    if not path.exists():
        continue
    names = []
    for file in sorted(path.glob('*.toml')):
        data = tomllib.loads(file.read_text())
        names.append(data.get('name'))
        for field in ('name', 'description', 'developer_instructions'):
            if not data.get(field):
                raise SystemExit(f'{file}: missing {field}')
    print(f'{rel}: {len(names)} valid agents: ' + ', '.join(names))
PY
