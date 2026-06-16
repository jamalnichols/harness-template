---
title: "refactor: Modularize harness template"
type: refactor
status: active
date: 2026-06-16
---

# refactor: Modularize harness template

## Summary

Refactor the harness template into a small enforced core with optional capability packs. The goal is to keep the useful anti-overclaim and verification machinery while reducing the default rule surface an agent must remember on every repo.

---

## Problem Frame

The current harness is still technically current: it uses `AGENTS.md`, progressive disclosure, explicit gates, scripts, and a completion-claim backstop in ways that match current agent guidance. The problem is operational load. Too many docs and role-specific instructions appear mandatory, which makes the template harder for an LLM to follow consistently and harder for a human to adopt in a new repo.

The review record in `PROGRESS.md` names the core useful parts: `AGENTS.md`, `docs/agent/README.md`, `scripts/agent/start-session.sh`, `scripts/agent/test-gate.sh`, `scripts/agent/security-gate.sh`, `scripts/agent/release-check.sh`, the active plan, and the completion-claim backstop. This plan turns that finding into a concrete refactor.

---

## Requirements

**Core harness behavior**

- R1. The default installed harness must have a smaller mandatory reading and update path than the current template.
- R2. The default core must preserve the anti-overclaim protections: active plan evidence, Completion Claim Contract, release gate, and Stop hook claim downgrade behavior.
- R3. The default core must preserve the basic startup and verification loop for harness/tooling repos and app repos.
- R4. The final router must make optional docs discoverable by trigger, not mandatory by default.

**Optional capability packs**

- R5. Product planning, feature backlog, product specs, frontend/mobile QA, security review, subagents, telemetry, and skill/eval workflows must be represented as optional packs or trigger-scoped modules.
- R6. Optional packs must have a clear activation surface so future agents can tell whether a pack is installed, merely available, or irrelevant.
- R7. Existing docs should not be deleted blindly; content should either remain in core, move behind a pack trigger, or be explicitly deprecated with compatibility notes.

**Verification and migration safety**

- R8. Release and state checks must fail only on core invariants by default, and must check optional-pack invariants only when that pack is active.
- R9. Tests must cover both a core-only template and a fuller template with optional packs active.
- R10. The README must explain how a new repo should adopt core-only versus full harness modes without reading every internal doc.
- R11. Existing committed history and progress notes must remain interpretable after the refactor.

---

## Key Technical Decisions

- **Core first, packs second:** The refactor should define the smallest useful core, then attach optional packs to it. This avoids a cosmetic rename of the existing sprawl.
- **Do not convert the harness into one giant skill:** Current skill guidance favors one-job skills, progressive disclosure, concise frontmatter, and eval-backed iteration. The harness should stay a repo control plane, not become a large SKILL.md surrogate.
- **Enforce only what scripts can check:** Mandatory instructions should be backed by `state-check.py`, `release-check.sh`, hook fixtures, or tests. Advisory docs should become trigger-scoped references.
- **Keep the Completion Claim Contract in core:** This is the highest-value guardrail. It prevents the common failure mode where an agent claims a feature is fixed after running adjacent checks.
- **Prefer compatibility over file churn:** Moving every optional doc into new folders would create noisy diffs and break existing references. First make routing and checks pack-aware; only move files when doing so clearly improves agent behavior.
- **Treat subagents as optional:** The repo-local agent collection is useful for larger work, but current tool guidance does not allow spawning unless the user explicitly asks. The default harness should not imply subagents are required for normal slices.

---

## High-Level Technical Design

```mermaid
flowchart TB
  A[New repo adopts harness] --> B[Core router and gates]
  B --> C[Core active plan]
  B --> D[Completion claim guard]
  B --> E[Baseline verification scripts]

  C --> F{Task trigger}
  F -->|product planning| P[Product planning pack]
  F -->|UI or mobile behavior| Q[Frontend and QA pack]
  F -->|auth, data, secrets, deploy| S[Security and release pack]
  F -->|large or delegated work| G[Subagent pack]
  F -->|skill authoring| K[Skill and eval pack]

  P --> R[Optional pack checks]
  Q --> R
  S --> R
  G --> R
  K --> R
  R --> E
```

The core path is always present. Pack paths activate only when the task or repo declares that pack relevant. Release checks should reflect this topology: core checks always run; pack checks run only when the pack is active.

---

## Scope Boundaries

In scope:

- Slim the default startup, routing, release, and done criteria.
- Add a pack model that makes optional docs and checks discoverable without making them mandatory.
- Update tests so the template proves both core-only and pack-active behavior.
- Update onboarding docs so a human can install the template without understanding the whole internal operating system.

Out of scope:

- Rewriting the whole harness into a plugin or skill.
- Changing global Codex configuration outside this repo.
- Reworking the actual custom agent prompts beyond routing them into an optional pack.
- Adding production app behavior; this template has no app runtime.
- Pushing, publishing a new tag, or changing the private GitHub repo release process.

### Deferred to Follow-Up Work

- A package manager or installer that copies only selected packs into a target repo.
- A full skill/eval harness for testing agent compliance with the trimmed instructions.
- A broader redesign of the custom subagent collection.

---

## Implementation Units

### U1. Define the core and pack contract

- **Goal:** Establish the durable distinction between mandatory core and optional packs.
- **Requirements:** R1, R4, R5, R6, R7.
- **Dependencies:** None.
- **Files:**
  - `docs/agent/README.md`
  - `README.md`
  - `docs/agent/PACKS.md`
  - `docs/agent/DECISIONS.md`
  - `docs/agent/QUALITY_EVIDENCE.md`
- **Approach:** Add a concise pack contract that names the core invariants, optional pack categories, activation signals, and compatibility rule. Keep the lifecycle router short and make it point to `PACKS.md` only when a task trigger matches a pack.
- **Patterns to follow:** Existing split between compact `AGENTS.md` kernel and detailed `docs/agent/README.md`; existing decision entries for quiet hooks and claim-to-evidence alignment.
- **Test scenarios:**
  - Test expectation: none -- this unit is documentation taxonomy and has no executable behavior by itself.
- **Verification:** A reader can identify the core path and optional packs without opening every `docs/agent` file.

### U2. Slim the default router and active-plan template

- **Goal:** Reduce default cognitive load while preserving the core completion and verification contract.
- **Requirements:** R1, R2, R3, R4.
- **Dependencies:** U1.
- **Files:**
  - `AGENTS.md`
  - `docs/agent/README.md`
  - `docs/agent/exec-plans/active/current.md`
  - `docs/agent/RELEASE_CHECKLIST.md`
  - `docs/agent/ENGINEERING_GATES.md`
- **Approach:** Make startup and done criteria reference only core artifacts by default. Move product/spec/backlog/subagent/security/frontend references behind trigger language. Keep the active plan's file-routing contract and Completion Claim Contract, but trim fields that duplicate `feature_list.json` or product docs unless the product pack is active.
- **Execution note:** Use characterization-style tests around `state-check.py` before changing the template shape.
- **Patterns to follow:** The existing meaningful-work definition and Artifact Routing Kernel should remain compact rather than being replaced by a larger checklist.
- **Test scenarios:**
  - Core-only active plan with filled routing and completion contracts passes release-state validation.
  - Core-only active plan does not fail because product brief, feature list, frontend, or subagent docs are unfilled.
  - Customized active plan with missing Completion Claim Contract still fails.
  - Final-answer Stop hook still blocks overclaims when the active plan records an evidence gap.
- **Verification:** Core startup and release flow remains enforceable with fewer required artifacts.

### U3. Make state and release checks pack-aware

- **Goal:** Move optional-doc enforcement out of the default release path and into explicit pack checks.
- **Requirements:** R6, R8, R9.
- **Dependencies:** U1, U2.
- **Files:**
  - `scripts/agent/state-check.py`
  - `scripts/agent/release-check.sh`
  - `scripts/agent/preflight.sh`
  - `scripts/agent/doctor.sh`
  - `tests/agent/test_state_check.py`
  - `tests/hooks/run.sh`
- **Approach:** Add a small representation of active packs, likely through `docs/agent/PACKS.md` conventions or a compact machine-readable section. Core mode should warn, not fail, on unfilled optional docs. Pack-active mode should validate the required docs and evidence for that pack. Avoid adding a broad new config system unless a simple manifest cannot express the needed state.
- **Execution note:** Start with failing state-check tests for core-only and pack-active behavior.
- **Patterns to follow:** Existing template-plan tolerance in `state-check.py`; existing release-time distinction between warnings and failures.
- **Test scenarios:**
  - Core-only fixture passes with no product brief, feature backlog, frontend doc, or subagent collection filled.
  - Product-pack-active fixture fails when `feature_list.json` has a passing feature without evidence.
  - Security-pack-active fixture fails or warns according to the security checklist contract selected in U1.
  - Unknown pack name produces a clear failure or warning rather than silently skipping checks.
  - Existing claim-to-evidence tests continue to pass unchanged.
- **Verification:** Test suite proves optional pack checks do not pollute the default core path.

### U4. Re-route optional docs without losing institutional knowledge

- **Goal:** Preserve useful guidance while making it trigger-scoped instead of always-on.
- **Requirements:** R4, R5, R7, R10, R11.
- **Dependencies:** U1, U2, U3.
- **Files:**
  - `docs/agent/PRODUCT_BRIEF.md`
  - `docs/agent/product-specs/index.md`
  - `docs/agent/product-specs/template.md`
  - `docs/agent/SLICE_VALIDATION.md`
  - `docs/agent/FRONTEND.md`
  - `docs/agent/SECURITY_CHECKLIST.md`
  - `docs/agent/SUBAGENT_COLLECTION.md`
  - `docs/agent/TEST_PLAN.md`
  - `docs/agent/EVALUATION_CHECKLIST.md`
  - `docs/agent/FAILURE_LOG.md`
  - `docs/agent/QUALITY_EVIDENCE.md`
- **Approach:** Add pack headers or short trigger blocks to optional docs. The aim is not to hide these files; it is to tell an agent when not to load them. Keep `FAILURE_LOG.md` and `QUALITY_EVIDENCE.md` available from core, but update their language so they are not touched for routine planning or tiny edits.
- **Patterns to follow:** Existing evidence-profile language in `QUALITY_EVIDENCE.md`; existing subagent invocation table in `SUBAGENT_COLLECTION.md`.
- **Test scenarios:**
  - Test expectation: none -- this unit changes guidance text, while executable behavior is covered in U3 and U5.
- **Verification:** Optional docs read as pack references, not mandatory startup artifacts.

### U5. Update onboarding and context generation for core versus full installs

- **Goal:** Make adoption practical for both lightweight repos and larger app repos.
- **Requirements:** R1, R4, R6, R10.
- **Dependencies:** U1, U2, U3, U4.
- **Files:**
  - `README.md`
  - `scripts/agent/context-pack.sh`
  - `scripts/agent/sync-global-agents.sh`
  - `.codex/agents/*.toml`
  - `docs/agent/CONTEXT_PACK.md`
  - `docs/agent/RELIABILITY.md`
- **Approach:** Update install docs to describe core mode and optional full mode. Adjust context-pack generation so it summarizes active pack status and only includes pack-specific snippets when relevant. Keep repo-local agents as a portable snapshot, but describe them as optional rather than central to default work.
- **Patterns to follow:** Existing context-pack path-based splicing for frontend and reliability content.
- **Test scenarios:**
  - Generated context pack for a core-only fixture does not include large optional-pack bodies by default.
  - Generated context pack for a pack-active fixture includes the relevant pack status and trigger-specific excerpts.
  - Sync-global-agents documentation remains accurate when agents are treated as optional.
- **Verification:** A new reader can choose core or full adoption from `README.md` without reading internal history.

### U6. Validate template copyability and record the migration

- **Goal:** Prove the modularized harness still works as a reusable template.
- **Requirements:** R3, R8, R9, R10, R11.
- **Dependencies:** U1, U2, U3, U4, U5.
- **Files:**
  - `tests/agent/test_state_check.py`
  - `tests/hooks/run.sh`
  - `PROGRESS.md`
  - `docs/agent/DECISIONS.md`
  - `docs/agent/QUALITY_EVIDENCE.md`
  - `docs/agent/exec-plans/completed/index.md`
  - `HARNESS_VERSION`
- **Approach:** Add final validation coverage for core-only and pack-active paths, run the standard harness gates, and record the architecture decision. Consider a minor version bump if the external template contract changes materially.
- **Execution note:** Treat the version bump as part of this unit only if the compatibility surface changes; otherwise leave versioning to a release follow-up.
- **Patterns to follow:** Prior progress entries for quiet hooks, start-session rename, file-routing contract, and claim-evidence alignment.
- **Test scenarios:**
  - Fresh temp copy of the template starts in core mode and passes harness gates with expected starter warnings only.
  - Full-mode or pack-active fixture validates pack-specific docs and still runs core gates.
  - Hook fixtures still pass for thin completion, full completion, evidence-gap overclaim, and honest downgraded claim.
  - Git diff check passes after docs and scripts settle.
- **Verification:** The template can be copied into a new repo and the core startup path works without requiring every optional doc to be filled first.

---

## Risks & Dependencies

- **Risk: trimming too much weakens safety.** Mitigation: keep the Completion Claim Contract, release gate, and Stop hook in core.
- **Risk: pack model becomes new ceremony.** Mitigation: use simple trigger rules and avoid a heavy package manager in this slice.
- **Risk: moving docs breaks references.** Mitigation: prefer trigger-scoped headers and router changes before physical moves.
- **Risk: tests overfit starter fixtures.** Mitigation: include both core-only and pack-active fixtures.
- **Dependency:** Existing local `.codex/config.toml` has an unrelated `max_threads` change; implementation must preserve or intentionally exclude it.

---

## System-Wide Impact

This refactor affects the harness control plane rather than app code. The main behavior change is what a future agent treats as mandatory. The completion safety posture should stay the same or improve: fewer default instructions, same core gates, clearer optional triggers.

For downstream users, the README becomes the adoption boundary. For future agents, `AGENTS.md` remains the short router; `docs/agent/README.md` becomes the core lifecycle manual; `docs/agent/PACKS.md` explains optional escalation.

---

## Alternative Approaches Considered

- **Keep the harness as-is:** Lowest implementation cost, but preserves the user-visible problem: too many rules for agents to follow consistently.
- **Delete most docs and keep only scripts:** Maximally lean, but loses useful product, QA, and security guidance for larger work.
- **Physically split the template into separate distributions:** Clean long-term shape, but too much packaging work for the first cleanup slice.
- **Recommended approach:** Make the current repo pack-aware first. This lowers cognitive load while keeping compatibility and test coverage.

---

## Documentation / Operational Notes

- Update `README.md` with a short core install path and a short optional-pack path.
- Keep `AGENTS.md` prose-first and compact; move detail to `docs/agent/README.md` or `docs/agent/PACKS.md`.
- Record the durable architecture decision in `docs/agent/DECISIONS.md`.
- Record evidence movement and any opened/closed gaps in `docs/agent/QUALITY_EVIDENCE.md`.
- Update `PROGRESS.md` before committing the implementation slice.

---

## Sources & Research

- Local review record: `PROGRESS.md` section `2026-06-16 — Reviewed harness template against current skills guidance`.
- Current core files inspected: `AGENTS.md`, `docs/agent/README.md`, `docs/agent/RELEASE_CHECKLIST.md`, `docs/agent/ENGINEERING_GATES.md`, `scripts/agent/state-check.py`, `scripts/agent/release-check.sh`, `.codex/hooks/turn_complete.py`.
- Current external guidance checked during review/planning: [OpenAI Codex skills](https://developers.openai.com/codex/skills), [OpenAI Codex customization](https://developers.openai.com/codex/concepts/customization), [OpenAI AGENTS.md guide](https://developers.openai.com/codex/guides/agents-md), [OpenAI Codex best practices](https://developers.openai.com/codex/learn/best-practices), [Agent Skills specification](https://agentskills.io/specification), and Anthropic Agent Skills overview/best-practices.
