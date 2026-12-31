---
name: regression-scout
description: "Use Regression Scout for explicitly requested or user-approved adjacent-regression checks after a concrete change: sibling flows, shared helpers, machine consumers and actual packaged behavior. Scope to real impact; not a second proof of the original fix or a mandatory gate."
license: MIT
---

# Regression Scout

A focused post-change regression lens. Use it only when the user explicitly
asks for adjacent-regression checking; ordinary implementation verification
does not automatically invoke this skill.

Use it after a fix, refactor, feature, schema change, CLI/output change, or
shared-helper edit when the main path already looks okay and the real question
is: what else might this have broken?

## When to Use

Within an explicitly requested adjacent-regression pass, focus on these surfaces:

- the user says "check for regressions", "what else did this break", "scan the surrounding area", or "make sure there are no holes"
- a change touched a shared helper, serializer, adapter, parser, config loader, CLI surface, schema, report shape, event payload, or exit-code behavior
- a fix appears correct but could have collateral fallout in adjacent flows
- the user authorized a bounded pass over neighboring surfaces before closeout

## Don’t Use For

- proving the original bug or feature claim without checking adjacent surfaces
- broad security review with no concrete change surface
- pure test-coverage review of a diff
- broad compatibility review with no specific change packet

## Core Stance

- Start from the diff or changed files, not the whole repo.
- Hunt adjacent breakage, not a second full proof of the main fix.
- Keep the pass bounded: changed files, direct consumers, one shared-helper layer, and one built or distributed surface if the change ships through a build/package step.
- Prefer runnable checks over speculation: focused tests, built-artifact runs, machine parses, neighboring routes, config validation, and error-path probes.
- A concern is not a regression. Call it newly introduced only when a comparable pre-change result establishes attribution. A current broken contract with unknown baseline is a defect, not proven regression.
- If nothing breaks, say so directly and name a material remaining unverified risk if one exists.

## Workflow

1. Pin pre-change revision/receipt (or unknown), candidate revision/dirty diff, current host/config, exact consumer and artifact identity when claimed; confirm the command, prerequisites, authorization and side effects. Define the change surface.
   - files changed
   - public surfaces changed (CLI flags, stdout/stderr, JSON/report shape, config schema, exit codes, payloads)
   - direct consumers and sibling flows
   - built artifacts or generated outputs users actually touch
2. Choose regression zones.
   - sibling commands, routes, or flows
   - machine consumers (parsers, scripts, snapshots, report readers)
   - error, empty, threshold, and invalid-config paths
   - shared helpers, adapters, or serializers
   - build-vs-source parity
   - large-input, edge-case, or degraded-behavior paths
3. Choose checks from the actual regression zones and completion claim.
   - Cover an adjacent happy path when the change can affect one.
   - Cover a relevant error, empty, or configuration edge when one exists.
   - Exercise a machine consumer when a machine-consumable surface changed.
   - Exercise a built artifact only when the authorized completion claim
     includes build or package behavior.
4. Run the smallest set of checks that closes the real risk.
5. Report only concrete findings, near misses, and the highest-risk area still left open.

## Check Selection

Use `references/check-matrix.md` when you want a fuller menu of checks by
change class.

Quick defaults:

- CLI / stdout / stderr / report-shape changes -> actual affected CLI/artifact if the delivery claim includes it + machine parse + relevant exit/stderr check
- config / validation / defaulting changes -> valid config + invalid config + omitted-default path
- parser / adapter / identifier-mapping changes -> intended path + sibling shared path + degraded path
- engine / pipeline / scoring changes -> direct signal + downstream consumer + nearby engine path
- build / packaging-sensitive changes -> rebuild only if relevant and authorized; real artifact run + verified output/parity

If the skill is being wired into a repo, use
`references/repo-activation-snippets.md` for copy-paste activation guidance.

## Output Format

Use these exact H3 headings in this order.

### Change Surface

- <surface>

### Regression Checks

- <check and result>

### Findings

- <regression or `none found`>

### Risk Left Open

- <untested but plausible issue>

## Reporting Rules

- Under `### Regression Checks`, include PASS (qualified oracle), FAIL (named contract broke), PRE_EXISTING (same failure verified before), BLOCKED (prerequisite/authority), INCONCLUSIVE (ambiguous evidence), or N/A. A current defect with unknown baseline remains unqualified as a new regression.
- If a machine-consumer check failed but the human-facing surface looked fine, treat that as a real finding.
- If the pass is clean, say `none found` under `### Findings` instead of padding the report.
- Under `### Risk Left Open`, name the highest material risk not ruled out, or state none within scope. Never report a clean pass when critical evidence is blocked.
- Do not spend most of the pass re-testing the exact feature claim.

## Common Failure Patterns

1. Source tests pass, built artifact breaks.
2. Human output works, machine consumer breaks.
3. Config drift hides the regression.
4. Shared-helper fix breaks a sibling path.
5. Adjacent consumer stayed stale.
6. The pass looked clean because the highest-risk leftover area was never exercised.

## Worked Example

`references/worked-example-center-geo-t25.md` shows a real packet where the
main feature looked fine but a machine-consumer contract was still broken.

## Verification Checklist

- [ ] I mapped the changed surface before picking checks.
- [ ] The selected checks cover the material adjacent risks without a fixed count.
- [ ] An adjacent happy path was checked when the change could affect one.
- [ ] A relevant error, empty, or config edge was checked when one existed.
- [ ] If the change touched a machine-consumable surface, I exercised a real machine consumer.
- [ ] If the authorized claim included build or packaging, I exercised the built or packaged artifact.
- [ ] I did not spend most of the pass re-proving the main feature.
- [ ] I reported `none found` plainly if nothing broke.
- [ ] I named the single highest-risk area still left open.

## QUADRA companion

Optional QUADRA companion: use only when adjacent-regression checking is explicitly requested, not automatically after every repair. Reuse affected contracts from Center Audit, Ladder Audit and CodePlan2; route a new concrete failure with uncertain cause to Center Audit, unclear layered failure to Ladder Audit, an obvious proven authorized repair directly, and consequential alternatives to CodePlan2. Recheck only the affected check and relevant actual destination; Evidence-first Delivery verifies substantial closeout. Do not invent a compulsory review stage.

When a substantial result may miss the original intent, optional check-intent reviews the whole request; check-ui-intent covers actual changed interfaces. Share one verdict, reuse evidence, no call back into active review.
