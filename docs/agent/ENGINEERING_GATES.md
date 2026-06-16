# Engineering Gates

Selective engineering discipline adapted from Superpowers. Use these gates when they reduce bugs, drift, or false completion. Do not add ceremony to tiny copy/style changes unless risk justifies it.

## 1. TDD / regression gate

Use for behavior changes, bug fixes, refactors, parsing, state machines, auth-adjacent logic, data transforms, and anything that previously regressed.

Default loop:
1. Write or identify the smallest failing test first.
2. Run the test and confirm it fails for the expected reason.
3. Make the minimum code change.
4. Run the same test and the relevant wider suite.
5. Refactor only after the green result is real.

If an automated test is not practical, document why in `docs/agent/TEST_PLAN.md` and replace it with a concrete claim-boundary or manual smoke gate.

## 2. Systematic debugging gate

Use for any failing test, build error, production bug, unexpected UI behavior, flaky behavior, or repeated failed fix.

Do not patch before root-cause evidence. Record:
- symptom and reproduction
- relevant command/log/screenshot
- hypotheses considered
- root cause found
- fix applied
- prevention added: test, checklist, script, or guardrail

Use `docs/agent/FAILURE_LOG.md` for failures that affected verification, hooks, release readiness, or future agent behavior.

## 3. Verification-before-completion gate

No completion claim without fresh evidence from this turn, and no completion
claim stronger than that evidence supports.

Before saying work is done, fixed, passing, or ready, fill the active plan's
Completion Contract:

- intended claim
- falsifier, including where the falsifier would show
- required evidence
- evidence collected
- evidence gap
- allowed final claim
- files and gates: required reads, allowed edits, commands run, skipped gates

The falsifier should name the boundary from the user or operator's perspective.
The harness should not try to hardcode every surface. It should force the agent
to name the boundary, gather evidence there when possible, and
downgrade the final claim when evidence is missing.

## 4. Parallelism / worktree gate

Use subagents only for independent problem domains. Prefer one agent per domain with narrow context and explicit write scope.

For parallel implementation on real code, prefer git worktrees or otherwise disjoint write sets. Parent Codex remains the integrator and reviewer. Do not let subagents commit, push, deploy, edit secrets, or run destructive git.

## 5. Review-response gate

Treat review feedback as technical evidence, not social performance.

For each review item:
1. Read the full finding.
2. Verify it against the codebase.
3. Accept, reject, or narrow it with technical reasoning.
4. Fix one item at a time.
5. Re-run the relevant verification.

Do not respond with performative agreement. Acknowledge by solving or by explaining the evidence.

## 6. Skill-extraction gate

If the same workflow repeats three times, or the same agent failure happens twice, consider extracting it into a local skill, script, checklist, or template.

A useful extracted skill has:
- a clear trigger condition
- a short operating procedure
- examples or tests where possible
- explicit non-goals so it does not overfire
