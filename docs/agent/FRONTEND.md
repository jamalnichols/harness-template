# Frontend

Use this when work touches UI, browser behavior, mobile ergonomics, copy, or design-system decisions.

## UI state requirements

For user-facing changes, consider:

- loading
- empty
- error
- success
- first-time vs returning user
- mobile/responsive
- keyboard/focus
- accessibility basics

## Validation

Prefer real browser evidence for UI claims:

```sh
scripts/agent/smoke-browser.sh <url>
```

Use screenshots, console logs, network failures, or responsive checks when they materially reduce risk.

## Design-system constraints

- Reuse existing components before creating new primitives.
- Keep copy clear and user-centered.
- Avoid visual churn outside the active plan.
- Record durable UI/product rules in a product spec, not chat.

## Known UI risks

- [Risk, breakpoint, or fragile flow.]
