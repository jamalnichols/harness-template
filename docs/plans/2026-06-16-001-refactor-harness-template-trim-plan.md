---
title: "refactor: Trim the Codex harness template to match progressive-disclosure discipline"
type: refactor
date: 2026-06-16
depth: standard
status: completed
origin: none (solo plan; grounded in superpowers:writing-skills token-economy guidance)
---

# refactor: Trim the Codex harness template

## Summary

The harness works (`doctor.sh` passes, tests green, actively maintained) but carries
~3x the instruction surface it needs. The always-loaded `AGENTS.md` runs ~1,000 words
against a ~200-word budget; the startup sequence is stated three times; the
"meaningful work" paragraph is duplicated verbatim; two overlapping contracts (12
fields total) gate every meaningful task; and `telemetry-summary.py` is 579 lines of
speculative infrastructure for a template with no project yet.

This refactor cuts that surface **without touching the safety skeleton**
(one-active-feature, pause-before-risky, evidence-before-"passing"). The load-bearing
move is merging the **File Routing Contract** and **Completion Claim Contract** into one
block — which is a parsed schema read by `state-check.py`, `release-check.sh`, and the
`turn_complete.py` Stop hook, so docs, parsers, hook, and tests change in lockstep.

Confirmed scope decisions (this session): **moderate trim**, **merge contracts into one
block**, **delete telemetry**, **standalone** (no downstream consumers → version bump +
DECISIONS/PROGRESS note, no migration doc).

---

## Problem Frame

Measured against the writing-skills baseline ("always-loaded context <200 words";
"if it's enforceable with validation, automate it — save documentation for judgment
calls"):

| Signal | Now | Target |
| --- | --- | --- |
| `AGENTS.md` (loaded every session) | ~115 lines / ~1,000 words | lean router, ~40 lines |
| Startup sequence statements | 3x (`AGENTS.md` Start Here + Artifact Kernel + `docs/agent/README.md`) | 1 canonical, others link |
| "Meaningful work" definition | verbatim in 2 active files | 1 canonical, one-line trigger in router |
| Per-task contracts | 2 sections, 12 fields | 1 merged section, ~7 fields |
| `telemetry-summary.py` | 579 lines + test, in core command list | deleted |

The harness both *documents* rules in prose **and** *enforces* them in scripts. The fix
is not to weaken enforcement — it's to stop restating in prose what a gate already fails
on, and to collapse the duplicated routing.

---

## Key Technical Decisions

- **KTD1 — The merged contract schema is the single source of truth.** One section
  (working name `## Completion Contract`) replaces both `## File routing contract` and
  `## Completion Claim Contract`. The schema is defined once in U1, then drives the
  template, the three parsers, and the prose. Nothing else may define contract fields.

- **KTD2 — Preserve the two fields the parser logic depends on.** `state-check.py`'s
  `allowed_claim_is_narrower(intended, allowed)` needs a distinct **Intended claim** and
  **Allowed final claim**; `turn_complete.py` needs **Evidence collected**, **Evidence
  gap**, **Allowed final claim** for its downgrade check. These survive the merge.
  Fields that collapse: **Claim boundary** (folds into the falsifier), and the
  File-Routing Contract's four fields (required reads / allowed edits / required
  commands / skipped gates) move under the same block as a compact **Files & gates**
  sub-block. Net: 12 → ~7 parseable fields.

- **KTD3 — Test-first on the parsers and hook.** `turn_complete.py` governs whether *any*
  agent can claim completion. Change fixtures and test expectations first, watch them
  fail against the old parser, then migrate the parser. A broken hook bricks the harness.

- **KTD4 — Don't rewrite history.** `docs/agent/exec-plans/completed/*` and existing
  `DECISIONS.md` entries that mention the old contracts or telemetry are archival.
  Leave them. Record this change by *appending* a new DECISIONS entry, not editing old
  ones.

- **KTD5 — AGENTS.md keeps triggers, not explanations.** The router states *what to do
  and when to pause*; the *why* and the file-by-file lifecycle stay in
  `docs/agent/README.md`, read on demand. One-line "meaningful work" trigger in the
  router; full definition lives once in `docs/agent/README.md`.

---

## Scope Boundaries

In scope:
- `AGENTS.md`, `docs/agent/README.md`, `RELEASE_CHECKLIST.md`, `ENGINEERING_GATES.md`,
  `QUALITY_EVIDENCE.md` prose
- `docs/agent/exec-plans/active/current.md` template
- `scripts/agent/state-check.py`, `release-check.sh`, `context-pack.sh`
- `.codex/hooks/turn_complete.py`
- `tests/agent/test_state_check.py`, `tests/hooks/run.sh` + fixtures
- delete `scripts/agent/telemetry-summary.py`, `tests/agent/test_telemetry_summary.py`;
  de-reference from `README.md`, `doctor.sh`, `test-gate.sh`
- `HARNESS_VERSION`, `DECISIONS.md` (append), `PROGRESS.md` (append)

Out of scope (true non-goals):
- The safety model: one-active-feature, hotfix carve-out, pause-before list — unchanged
- Gate *logic* beyond the contract-field parsing (test/security/browser/mobile gates'
  internal behaviour stays as-is)
- The `AGENTS.md`/Codex format itself
- The 12 subagent TOMLs

### Deferred to Follow-Up Work
- Risk-tiered ceremony (skip contract for low-risk slices) — considered and **not**
  chosen this round; revisit if the merged single block still feels heavy on trivial work.
- Further consolidation of the 16 docs into ~8 (the "aggressive" option) — only if the
  moderate trim proves insufficient.

---

## High-Level Technical Design

Dependency spine — the schema decision gates everything; parsers+tests move as one
test-first unit before the prose that describes them:

```mermaid
graph TD
    U1[U1: Define merged contract schema] --> U2[U2: Migrate parsers + hook + tests test-first]
    U1 --> U3[U3: Rewrite active-plan template]
    U2 --> U4[U4: Collapse AGENTS.md to lean router]
    U3 --> U4
    U4 --> U5[U5: De-dup contract-referencing docs]
    U6[U6: Delete telemetry] --> U7
    U5 --> U7[U7: Record + verify: version, DECISIONS, PROGRESS, doctor, tests]
    U2 --> U7
```

U6 is independent and can land in parallel; U7 is the verification/record gate that
closes the slice.

---

## Implementation Units

### U1. Define the merged contract schema
**Goal:** Produce the one authoritative field list for `## Completion Contract` that
U2–U5 consume. No file rewrites yet beyond writing the schema down.
**Requirements:** KTD1, KTD2.
**Dependencies:** none.
**Files:** `docs/agent/README.md` (add a short "Completion Contract schema" subsection as
the canonical definition).
**Approach:** Directional field set (final names settled here, not in code):

```text
## Completion Contract
- Intended claim:        [what the agent wants to say at the end]
- Falsifier:             [what would make that claim false, and where it'd show]
- Required evidence:     [evidence needed before the claim]
- Evidence collected:    [evidence gathered this turn]
- Evidence gap:          [missing evidence, or "none"]
- Allowed final claim:   [strongest honest claim; must be <= evidence]
- Files & gates:         required reads; allowed edits; commands run; skipped gates + reasons
```

`Files & gates` absorbs the entire old File Routing Contract as one sub-block.
**Patterns to follow:** existing field semantics in `state-check.py:17-32`.
**Test scenarios:** none — definitional unit. `Test expectation: none -- schema
definition consumed by later units.`
**Verification:** U2's tests encode the schema; a reviewer can diff the field list
against `state-check.py` constants and find a 1:1 mapping.

### U2. Migrate parsers, hook, and tests to the merged schema (test-first)
**Goal:** All three parsers read one `## Completion Contract` section with the U1 fields;
tests prove it before the parser changes.
**Requirements:** KTD1, KTD2, KTD3.
**Dependencies:** U1.
**Files:**
- `scripts/agent/state-check.py` (collapse `SECTION`/`ROUTING_CONTRACT_FIELDS`/claim
  field tuples into one set; keep `allowed_claim_is_narrower`)
- `.codex/hooks/turn_complete.py` (single-section parse; keep downgrade check)
- `scripts/agent/release-check.sh:25` (required-section list → single `Completion Contract`)
- `scripts/agent/context-pack.sh` (any contract-section reference)
- `tests/agent/test_state_check.py`
- `tests/hooks/run.sh` and `tests/hooks/fixtures/turn_complete-*.json` (regenerate all
  five: full, thin, honest-gap, overclaim-gap, non-claim)
**Approach:** Update fixtures + test expectations to the new schema first; run, watch
fail; then migrate `state-check.py` and `turn_complete.py`; then the shell required-list.
**Execution note:** Start by rewriting the test fixtures and expectations for the new
single-section schema and watching them fail against the current parsers — characterize
before changing the hook that gates all completion claims.
**Patterns to follow:** existing `section_body` / `field_body` helpers in
`state-check.py`; existing fixture shape in `tests/hooks/fixtures/`.
**Test scenarios:**
- Happy: a plan with a fully-filled `## Completion Contract` → `state-check.py` reports
  no errors; `turn_complete.py` allows the completion claim.
- Edge: `Evidence gap: none` → accepted (matches existing `is_none_gap` allowance).
- Error: any required field empty/placeholder → `state-check.py` emits
  "has no real content for: <field>".
- Error: `Allowed final claim` broader than `Intended claim` on a passing plan →
  `allowed_claim_is_narrower` fails (port the existing assertion).
- Error: status `passing` but `Evidence collected` empty → overclaim error fires.
- Hook: `overclaim-gap` fixture (claims done, gap unaddressed in message) → hook blocks;
  `honest-gap` fixture (message communicates the downgrade) → hook allows.
- Hook: `non-claim` fixture (no completion language) → hook is a no-op.
- Regression: old two-section plan → produces a clear "missing required section:
  Completion Contract" rather than a silent pass.
**Verification:** `bash tests/hooks/run.sh` and the `state-check` test suite pass; manual
run of `turn_complete.py` against each fixture matches expected allow/block.

### U3. Rewrite the active-plan template
**Goal:** `current.md` carries one `## Completion Contract` block and a slimmed field set
matching U1; drop the separate `## File routing contract` and `## Completion Claim
Contract` headings and the now-redundant completion checklist items.
**Requirements:** KTD1.
**Dependencies:** U1.
**Files:** `docs/agent/exec-plans/active/current.md`.
**Approach:** Replace the two old sections with the merged block; fold the 10-item
completion checklist down to the items not already enforced by a gate (avoid restating
what `release-check.sh` fails on).
**Patterns to follow:** current template structure; keep `## Slice validation`,
`## Scope`, `## Risks and pause conditions`.
**Test scenarios:** `Test expectation: none -- template file; behaviour covered by U2's
parser tests run against a filled copy.`
**Verification:** fill the template with a dummy slice and run `state-check.py` against
it → no errors; `release-check.sh` finds the required section.

### U4. Collapse AGENTS.md to a lean router
**Goal:** `AGENTS.md` becomes triggers + pause list + source-of-truth map, ~40 lines.
The startup sequence and "meaningful work" definition appear once; the router links to
`docs/agent/README.md` for the rest.
**Requirements:** KTD5.
**Dependencies:** U2 (so the router references the merged contract), U3.
**Files:** `AGENTS.md`.
**Approach:** Keep: Start-Here (the read/run list, stated once), one-line meaningful-work
trigger, Work Rules (one-feature, hotfix pointer), Pause-Before list, Source-of-Truth
map, "gates are the source of truth for done". Remove: the duplicate "Artifact Routing
Kernel" (merge into Start-Here), the verbatim meaningful-work paragraph (link to README),
the "Before Code" 9-step and "Done Means" 11-item lists (replace with a pointer to the
merged contract + `docs/agent/README.md` lifecycle).
**Patterns to follow:** writing-skills lean-router shape; the existing Source-of-Truth
Map is already good and stays.
**Test scenarios:** `Test expectation: none -- router prose. Word-count check is the
acceptance gate.`
**Verification:** `wc -w AGENTS.md` core under ~250 words; every removed instruction has
a live link to where it now lives (grep each pause/contract term resolves to README);
`doctor.sh` still PASS (it only checks AGENTS.md presence).

### U5. De-duplicate the contract-referencing docs
**Goal:** `docs/agent/README.md`, `RELEASE_CHECKLIST.md`, `ENGINEERING_GATES.md`,
`QUALITY_EVIDENCE.md` reference the single merged contract and the single startup-
sequence/meaningful-work definitions instead of restating them.
**Requirements:** KTD1, KTD5.
**Dependencies:** U4.
**Files:** `docs/agent/README.md`, `docs/agent/RELEASE_CHECKLIST.md`,
`docs/agent/ENGINEERING_GATES.md`, `docs/agent/QUALITY_EVIDENCE.md`.
**Approach:** In `README.md`, keep the file-by-file routing table (it's genuinely useful)
but replace the two-contract write-up with the merged schema (canonical home) and remove
the second copy of the meaningful-work paragraph + startup list. In the other three,
swap "File routing contract / Completion Claim Contract" references for "Completion
Contract".
**Patterns to follow:** existing table in `README.md:136`.
**Test scenarios:** `Test expectation: none -- prose. Consistency grep is the gate.`
**Verification:** `grep -rn "File routing contract\|Completion Claim Contract"` over
active (non-`completed/`) files returns nothing; `grep "meaningful work"` returns one
canonical definition site plus link-only mentions.

### U6. Delete telemetry-summary infrastructure
**Goal:** Remove the 579-line script and its test; de-reference from the command list and
gates. History in `completed/` stays.
**Requirements:** confirmed scope decision (delete).
**Dependencies:** none (parallel to U1–U5).
**Files:** delete `scripts/agent/telemetry-summary.py`,
`tests/agent/test_telemetry_summary.py`; edit `README.md` (remove the Telemetry section +
command-list line), `scripts/agent/doctor.sh` (remove the telemetry-summary PASS check),
`scripts/agent/test-gate.sh` (remove telemetry reference).
**Approach:** Straight removal. Confirm no other script *sources/execs* the file before
deleting (grep showed only doctor/test-gate/README + historical plans).
**Patterns to follow:** n/a.
**Test scenarios:**
- After deletion, `bash scripts/agent/doctor.sh` exits 0 with no telemetry line and no
  missing-file FAIL.
- `bash scripts/agent/test-gate.sh` runs without referencing the deleted script.
- `grep -rn telemetry` over active files (excluding `completed/`) returns only intentional
  historical-context mentions, if any.
**Verification:** the two commands above; clean grep.

### U7. Record the change and verify the whole slice
**Goal:** Bump version, log the decision, append progress, and prove the harness still
passes end-to-end.
**Requirements:** KTD4; standalone scope decision.
**Dependencies:** U2, U5, U6.
**Files:** `HARNESS_VERSION` (0.1.0 → 0.2.0), `docs/agent/DECISIONS.md` (append entry:
merged contract + telemetry removal + lean router, with rationale and the writing-skills
basis), `PROGRESS.md` (append session record).
**Approach:** Minor-version bump (breaking change to the plan-file schema, but standalone
so no consumer to migrate). DECISIONS entry must note the schema change so a future agent
doesn't reintroduce the two-contract split.
**Patterns to follow:** existing DECISIONS.md and PROGRESS.md entry formats.
**Test scenarios:** `Test expectation: none -- bookkeeping; the verification below is the
acceptance gate for the whole plan.`
**Verification (full-slice gate):**
- `bash scripts/agent/doctor.sh` → exit 0, all PASS.
- `bash tests/hooks/run.sh` → pass.
- `python3 -m pytest tests/agent/test_state_check.py` (or the repo's runner) → pass;
  confirm `test_telemetry_summary.py` is gone, not failing.
- Fill `current.md` with a dummy passing slice → `release-check.sh` and `state-check.py`
  accept it under the new single-section schema.

---

## Risks & Dependencies

- **R1 — Breaking the Stop hook.** `turn_complete.py` gates all completion claims; a
  schema mismatch could block every "done" message (or worse, silently pass overclaims).
  *Mitigation:* KTD3 test-first; regenerate all five fixtures; manual per-fixture run
  before U4/U5 touch prose.
- **R2 — Parser/prose drift.** If docs describe one schema and `state-check.py` parses
  another, plans pass review but fail the gate (or vice-versa). *Mitigation:* U1 single
  source of truth; U5 consistency grep; U2 lands before the prose that describes it.
- **R3 — Over-cutting AGENTS.md.** Removing a trigger the model actually needs (e.g.,
  pause-before) degrades safety. *Mitigation:* the pause list and one-feature rule are
  explicitly retained; only *duplicated* and *gate-enforced-elsewhere* prose is removed.
- **R4 — Historical-doc churn.** Editing `completed/` plans or old DECISIONS entries
  would rewrite history. *Mitigation:* KTD4 — append only; greps in U5/U6 exclude
  `completed/`.

Dependency summary: U1 → {U2, U3} → U4 → U5 → U7; U6 ∥ ; U7 closes.

---

## Sources & Research

- `superpowers:writing-skills` (loaded this session): always-loaded context <200 words;
  "if it's enforceable with validation, automate it — save documentation for judgment
  calls." This is the yardstick the trim targets.
- In-repo measurement (this session): `AGENTS.md` ~1,000 words; 16 docs / 1,240 lines;
  73 imperative rule lines; `telemetry-summary.py` 579 lines; `doctor.sh` exit 0.
- Parser coupling evidence: `state-check.py:9-32`, `release-check.sh:25`,
  `turn_complete.py:20-26`, `tests/hooks/fixtures/`.

No external research — internal refactor against an in-repo + skill baseline.
