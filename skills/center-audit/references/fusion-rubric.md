# Fusion reference (paths relative to the skill root)

## Fusion

After the frontier ends, fuse all deltas.

### Result status

- **DEFECT_CONFIRMED**: C0 or a pivoted claim is proven with a complete enough causal mechanism.
- **NO_DEFECT_CONFIRMED**: the concern is disproven or no violated contract is supported by the inspected evidence.
- **INCONCLUSIVE**: a material link, runtime condition, or contract authority remains unresolved.

### Mutation likelihood

- **CERTAIN**: direct executed or source-proven path with no material unproven link
- **LIKELY**: complete static path with corroboration, but no executed reproduction
- **POSSIBLE**: environment-dependent path or one material unproven link
- **UNLIKELY**: strong isolation or negative evidence contradicts propagation

### Impact

- **CATASTROPHIC**: credible data loss, security breach, irreversible action, or silent systemic corruption
- **HIGH**: state corruption, broken persistence, public contract failure, false success, or broad incorrect output
- **MEDIUM**: recoverable functional failure, degraded workflow, or bounded incorrect behavior
- **LOW**: localized recoverable defect with limited consequence

### Confidence

- **HIGH**: strong direct evidence, target revision captured, no unresolved material contradiction, and appropriate corroboration
- **MEDIUM**: direct evidence exists but runtime, environment, or one trajectory link remains incomplete
- **LOW**: weak anchor, conflicting evidence, incomplete search domain, or unverified assumptions

Also record reproducibility: `DETERMINISTIC | INTERMITTENT | NOT_REPRODUCED | NOT_APPLICABLE`.

### Trajectory

Every arrow requires:

- edge type
- evidence ID
- exact anchor
- mechanism proving the hop

An unproven link ends the confirmed trajectory. One material unproven link forbids `CERTAIN`. Two sequential unproven links make the path a hypothesis, not a finding.

Use `references/evidence-model.md` for evidence strength, negative evidence, contradictions, and trajectory format.
