---
name: ladder-audit
description: "Use Ladder Audit when a workflow fails across multiple layers, components pass individually but integration fails, or the real end-to-end test is slow, costly or ambiguous. Isolate the failing boundary, run the smallest useful diagnostic ladder when authorized, and verify the original outcome. Review weak integration plans. Not for a localized bug."
metadata:
  version: "1.2.1"
  methodology: "outcome-anchored-scaffold-fading"
  tags: [testing, debugging, integration, curriculum, capability, preflight, audit]
  compatibility: "Agent Skills-compatible coding agents with repository read access. Test runners, fixtures, disposable environments, observability, and subagents are optional accelerators. Audit-only mode is read-only; execution requires the existing task authority."
  whenToUse: "Isolate an ambiguous multi-layer failure or qualify a costly integration path."
---

# Ladder Audit

Turn one real outcome into the smallest sequence of experiments that makes each failure informative.

The method is inside-out, but execution begins at the **deepest unproven boundary**, not automatically at the innermost loop:

1. Preserve the unchanged final outcome.
2. Freeze capabilities already proven by relevant evidence.
3. Supply outer prerequisites around the deepest unproven capability.
4. Remove one capability-class scaffold per rung.
5. Stop advancing at the first material failure and route it to one owner.
6. Graduate through the unchanged real outcome.

This is not a recipe generator, a test matrix factory, or permission to teach production the answers.

## Progressive disclosure

This file is sufficient for ordinary use.

- Load [the formal output template](references/output-template.md) only when the user requests a reusable audit artifact, a downstream implementation contract, or a complex multi-track plan.
- Load [worked examples](references/worked-examples.md) only when applying the method to an unfamiliar domain or when rung orthogonality is disputed.
- Do not load both references merely for reassurance.

## QUADRA routing (optional)

Choose the tool that resolves the current uncertainty, not a fixed sequence:

- center-multigeometry (Center Geo; Hermes alias structural-risk-mapping): map structural risk and plausible boundaries. Scanner signals are hypotheses, not defects.
- ladder-audit: isolate which boundary fails when an actual end-to-end outcome has multiple plausible owners or is costly to replay.
- center-audit: prove or disprove a specific evidence-backed defect, establish cause and safe repair contract.
- codeplan2: compare genuinely different repair mechanisms when the choice is consequential; an obvious repair goes directly to implementation.
- Optional: regression-scout for requested adjacent-regression review; director-evidence-first-delivery for substantial acceptance and real destination proof.
- Before handing back implemented work, use optional check-intent for the whole request or check-ui-intent for a changed interface. For mixed work share one verdict. Reuse current observations and revisit only uncovered or invalidated claims. Stay within the original scope.

Pass the original outcome and protected invariant, exact revision/environment/identity, observed evidence (with provenance), unresolved boundary or failed falsifier, owning component, allowed and forbidden effects, next qualified observation, and final endpoint. A scanner signal is only a lead; route to Ladder for ambiguous cross-layer outcomes, Center for a concrete claim with uncertain cause, CodePlan2 only for meaningful alternatives, direct for a proven obvious fix. Reuse unchanged proof. Before calling any tool or sibling, discover the actual enabled skill, exact source/version, executable, dependencies, target path/profile, current state and relevant permissions; inspect unfamiliar execution and side effects (writes, network, cost, credentials) before running. Missing prerequisites are blocked, not success; apply a suitable principle manually only with honest attribution. All eight shipped skills install together; invocation is optional. Methods never confer new authority.

## Choose the mode

- DESIGN / TRIAGE / REVIEW: read-only design or review. Run permitted observations only; do not edit production.
- EXECUTE: when the user has requested actual debugging, repair, qualification or completion, execute the next useful rung, route proven failures to authorized repair, and graduate through the unchanged outcome. Read [execution mode](references/execution-mode.md) for its compact operational contract.
- Ordinary first-pass work needs no formal artifact. Use the formal output only for a durable or complex handoff.

## Applicability and value gate

Use Ladder Audit when either condition holds:

- At least two independently failing capability classes remain plausible.
- A full run is costly or ambiguous enough that focused separation materially improves diagnosis.

Return `NOT_APPLICABLE` when one owner is already localized, the outcome is simple, or the proposed ladder costs roughly as much as the broad run without reducing uncertainty.

Every detailed rung must pass this value test:

```text
Will this rung materially narrow failure ownership, prove a reusable boundary,
or reject a source-level contradiction earlier than the broad run?
```

If not, remove or merge it.

Detail only the **smallest evidence-useful next diagnostic tranche**. Add a rung only while it materially reduces current uncertainty or avoids more expensive discovery at graduation. Stop extending the tranche when another rung adds no material diagnostic value or when the tranche's cost approaches unchanged graduation. Keep later capability paths provisional until evidence reaches them.

## Core doctrine

1. **Outcome first.** Start from one real user or product result, not a toy capability list.
2. **Unchanged graduation.** Record the exact final request or workflow before designing rungs.
3. **Deepest unproven boundary.** Do not re-prove accepted inner primitives without new contradictory evidence. Every freeze is scoped to its revision, environment, and contract.
4. **One new material uncertainty per rung.** Remove one capability-class scaffold while holding other unproven conditions fixed. A paired boundary is allowed only when evidence shows the responsibilities cannot be isolated.
5. **External scaffolds only.** Fixtures and supplied prerequisites live in test setup, not hidden production branches.
6. **Qualified independent oracle.** Success must be observable outside the action's own claim and sensitive to failure.
7. **Clean ordinary rungs.** Restore relevant durable and environmental state unless the rung explicitly tests recovery.
8. **Evidence-gated pre-fixes.** Pre-fix only proven shared contradictions at existing ownership seams.
9. **Stop advancement at first material failure.** Localize and repair before advancing outward.
10. **Bounded transfer.** Use the smallest set of meaningful variations needed to detect test-shaped production logic.
11. **Final authority remains broad.** Component success never replaces unchanged end-to-end acceptance.
12. **Recovery is explicit.** Add Stop, retry, restart, timeout, or duplicate-request rungs only when the real outcome claims them.

## Terms

- **Outcome contract**: the real result, permissions, identities, and observable postconditions.
- **Capability class**: one responsibility that can fail independently, such as parsing, binding, execution, persistence, or verification.
- **Scaffold**: a test-only supplied condition that removes one capability class from the current rung.
- **Rung**: one experiment that activates one newly unproven capability class.
- **Transfer probe**: one bounded variation proving the repair is shared rather than memorized.
- **Graduation gate**: the unchanged broad outcome from its natural starting condition.

## Audit frame

Capture mode, exact repository/revision/environment, workspace state, unchanged outcome and graduation, independent final oracle, current failure, full-run cost, reset and proven contracts. Formal frame: [output template](references/output-template.md). Use only the fields that affect the next experiment.

## Workflow

### 1. Define the outcome contract

Record:

- exact requested result
- authorized and forbidden mutations
- exact identities that must survive, such as user, order, record, target, site, fixture, transaction, or artifact
- final observable postconditions
- natural graduation state
- retry, cancellation, or restart expectations

A rung may supply prerequisites. It may not weaken the final contract.

### 2. Build the bounded capability map

Trace only capabilities required by the outcome. Mark each node:

```text
PROVEN       relevant evidence already accepts the boundary
UNPROVEN     required but not independently established
CONTRADICTED source or runtime evidence violates the required invariant
EXTERNAL     ownership marker only; also record PROVEN, UNPROVEN or CONTRADICTED
```

Common classes include intent and authorization, plan compilation, state representation, dependency acquisition, target binding, deterministic execution, ownership/concurrency, persistence, verification/settlement, recovery, and cleanup.

Do not turn the map into a whole-repository architecture tour.

### 3. Choose the deepest unproven boundary

Find the shortest path from supplied prerequisites to one independently verifiable effect.

Examples:

- build system: validated graph -> execute one target -> verify artifact
- import service: parsed row -> persist normalized record -> verify transaction state
- agent workflow: typed tool invocation -> correlated result -> verify exact target effect
- game builder: audited next cell -> place -> verify

If this inner loop is already proven, skip it. Start at the nearest outward boundary that remains unproven or contradicted. For incomparable boundaries, select the lowest-cost useful unknown on the blocked dependency path. An initial anchor may establish this capability with outer prerequisites supplied; subsequent rungs remove a material scaffold class.

### 4. Inventory scaffolds

List every supplied simplification and the capability it temporarily removes:

- final inputs supplied
- exact target prebound
- plan prevalidated
- authentication established
- dependency or workstation already available
- concurrency disabled
- retries disabled
- natural-language interpretation bypassed
- clean process and durable state supplied

Every in-scope scaffold needs a removal rung or an explicit statement that it is outside the final outcome.

### 5. Design the next diagnostic tranche

Use only tracks required by the capability map, typically:

- execution and verification
- dependency acquisition
- environment and target binding
- intent and orchestration
- persistence and recovery

For each rung, name its claim, proven baseline, one supplied scaffold removed, active owner, exact initial state and request, qualified oracle, failure route, reset, any transfer probe and what passing freezes. Use the formal template only for a durable handoff.

Before execution, mark the rung `READY` or `BLOCKED`. After an attempt, use PASS, FAIL, BLOCKED or INCONCLUSIVE. Missing/stale prerequisites, setup, reset, authority or observer are BLOCKED at any time; a valid but nondiscriminating observation is INCONCLUSIVE; only a qualified falsified invariant is FAIL.

Reject or split a rung when one removed item activates several unproven classes. If two responsibilities are physically inseparable, mark a minimal paired boundary, name both owners, and use a contrast or ablation that can distinguish their contributions. For nondeterministic systems, specify the repetition count or statistical threshold before execution; one lucky pass is not proof.

### 6. Qualify the oracle

An oracle is acceptable only when it includes:

1. **Pre-state** proving an attributable delta or, for intended idempotency/recovery, an explicitly expected unchanged state with correlated receipt; stale pre-existing success is not proof.
2. **Expected delta** or exact final identity.
3. **Independent observer** such as database state, filesystem hash, server state, external API response, or separately captured runtime state.
4. **Sensitivity evidence** through a failing-before case, negative control, or a demonstrated ability to detect a known wrong state when practical.

An unavailable or stale oracle is BLOCKED; a valid observer that cannot distinguish the requested target from an easier substitute is INCONCLUSIVE; neither is a pass.

### 7. Run the pre-fix gate

A pre-fix is eligible only when all are true:

1. Prior runtime evidence or current source directly contradicts the required invariant.
2. The invariant is shared, not a scenario noun or known-answer route.
3. The repair belongs at an existing ownership seam.
4. A focused failing-before and passing-after check is possible.
5. Preserve final broad acceptance unchanged; run when authorized, otherwise mark graduation BLOCKED. This does not prohibit independent authorized repair.

Typical eligible contradictions include flattened multiblock state, lost exact identity, false acceptance correlation, non-idempotent replay, terminal results erased before acknowledgement, premature ownership release, or success recorded before verification.

Suspicion alone becomes a rung or Center Audit case, not a speculative edit. DESIGN/TRIAGE/REVIEW record proposed pre-fixes only. Test execution never grants repair authority; only authorized EXECUTE can modify production.

### 8. Isolate and reset

Every ordinary rung needs a manifest covering relevant revision, dependencies, runtime, namespace, initial data/files/inventory, active jobs or locks, configuration, and log or trace correlation.

Before unfamiliar execution inspect the actual command, dependency/profile/config/revision, active owners, scope, network, credentials, cost and side effects. Fail closed on stale state, wrong environment, failed setup, concurrent traffic, unexpected identity or an unexplained already-satisfied oracle. Reconcile uncertain effects by receipt before retrying. A correlated expected no-op can pass an idempotency rung.

Only recovery rungs intentionally preserve partial state, and they must name exactly what survives.

### 9. Execute and route

For each rung:

1. Assert the initial-state manifest.
2. Run the request without coaching production behavior.
3. Capture the qualified oracle.
4. Pause advancement on FAIL, BLOCKED or INCONCLUSIVE; localize, resolve or report the exact barrier. Continue independent authorized work.
5. Route a qualified failed invariant with uncertain cause to Center Audit. Retain the unknown boundary if observation is insufficient; implement only an independently authorized proven repair. Multiple consequential choices go to CodePlan2.
6. Rerun the affected rung; run a transfer probe only when evidence might be fixture-shaped or the changed contract materially differs.
7. Freeze the accepted boundary for the tested revision, environment, and contract, then advance.

Do not compensate with longer timeouts, extra retries, or scripted shortcuts unless evidence proves the budget itself is the defect.

### 10. Transfer and graduate

After a meaningful tranche, use only the materially different probes needed to show that the accepted behavior transfers rather than memorizes the scaffold. Useful variations include another valid input family, orientation, target, dependency implementation, batch size, or a closer decoy that must not satisfy exact identity. Stop adding probes when they no longer reduce uncertainty about shared behavior.

Graduation requires:

- the exact unchanged request or workflow
- the natural initial state
- independent final-state verification
- no hidden rung provisioning
- no scenario-specific production branch
- controlled recovery replay when recovery is claimed

Record graduation PASS, FAIL, BLOCKED, INCONCLUSIVE or NOT_RUN against the natural path and unchanged oracle. Method closure is not successful delivery; only PASS establishes the observed outcome. A ladder without graduation proves components, not the product.

## Review mode

When reviewing an existing ladder or test plan, read [review-mode.md](references/review-mode.md) for the exact failure patterns. To design a new bounded ladder, use the workflow above.

## Stop conditions

Stop expanding (not necessarily the authorized repair job) when:

- one failed rung has localized the defect
- a safety, permission, or irreversible-mutation boundary is reached
- the oracle cannot be qualified
- the environment cannot be reset or isolated truthfully
- the next rung does not reduce uncertainty
- the next rung costs roughly as much as graduation
- detailing further provisional tracks would no longer improve the smallest evidence-useful next tranche

## Do not encode

Never add production logic for rung IDs, fixture names, campaign IDs, known coordinates, expected action sequences, or supplied answers. Never let a nearer substitute satisfy an exact-identity continuation. Never reuse leftovers between ordinary rungs. Never call a scaffolded pass full autonomy.

## Default output

For ordinary requests, use these headings:

### Applicability
### Outcome and Graduation
### Capability Map
### Next Ladder Tranche
### Pre-Fix Candidates
### Isolation and Oracles
### Failure Routing
### Recommended First Rung
### Do Not Encode

Keep the answer proportional. Use [the formal output template](references/output-template.md) only when a durable downstream contract is needed.

## Completion standard

The audit is complete when it gives an applicability verdict, one unchanged outcome, a bounded capability map, explicit scaffolds, the smallest valuable orthogonal next tranche, qualified oracles and reset rules, evidence-gated pre-fixes, bounded transfer probes, defect routing, and a recommended starting rung.

A plan-only audit does not claim the system works. EXECUTE completes only when the unchanged outcome and relevant recovery are independently verified, or the precise remaining blocker is recorded and all independent authorized work is finished.
