# Reliability

This file tells Codex how to prove the project still works.

## Startup path

```sh
scripts/agent/start-session.sh
```

Set these per repo when needed:

```sh
INSTALL_CMD="npm install"
VERIFY_CMD="npm run lint && npm test && npm run build"
START_CMD="npm run dev"
```

## Baseline verification

- Harness preflight: `scripts/agent/preflight.sh`
- Test/build gate: `scripts/agent/test-gate.sh`
- Security gate: `scripts/agent/security-gate.sh`
- Release gate: `scripts/agent/release-check.sh`

## Golden paths

Record the smallest user flows that must survive every meaningful change.

| Flow | How to run | Evidence expected | Last verified |
| --- | --- | --- | --- |
| [flow] | [command/browser/mobile steps] | [what proves it] | YYYY-MM-DD |

## Runtime signals

- Logs to inspect:
- Browser console/network signals:
- Mobile/simulator signals:
- Performance or reliability budgets:

## Known weak checks

- [Check that is missing, flaky, slow, or manual-only.]
