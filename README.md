# OCTA | Evidence-driven engineering

![OCTA | Eight engineering instruments](assets/quadra-octa-splash.svg)

**Map. Isolate. Prove. Decide.** Current release: 1.2.1. Four independently selectable engineering skills, with four optional-at-invocation companions. Not a doctrine, orchestration service, forced checklist, or new permission system.

| Core | Native invocation | Use when |
|---|---|---|
| Map — Center Geo | center-multigeometry (Hermes: structural-risk-mapping) | unknown structural risk or dependency hotspots |
| Isolate — Ladder Audit | ladder-audit | a multi-layer workflow fails, costly or ambiguous integration |
| Prove — Center Audit | center-audit | specific falsifiable defect, uncertain causal owner |
| Decide — CodePlan2 | codeplan2 | consequential choice between credible mechanisms |

Optional companions: Regression Scout (regression-scout) for explicitly requested adjacent-regression checks; Evidence-first Delivery (director-evidence-first-delivery) for substantial end-to-end acceptance; Solution Intent Arbiter (check-intent) for whole-request acceptance and UI Intent Arbiter (check-ui-intent) for actual visual/interaction intent. Mixed tasks share one verdict and existing evidence. The methods do not have to run together. The stable Evidence-first Delivery invocation retains its historical prefix for compatibility.

Route by uncertainty: Geo signal is not a defect; Ladder boundary failure is not causal proof unless independently established; Center's causal evidence is not authorization; CodePlan2 choice is not implementation or delivery. Skip steps already proven and go direct for obvious repairs. Each skill can refer to another by its stable native name. No additional skill is mandatory. The CodePlan2 counterargument method is a reference, not an extra selectable skill.

## Find engineering defects before they become regressions

OCTA is a toolkit for coding agents and engineers: four independent QUADRA core instruments, four optional verification companions. Use a single instrument for a local problem or compose them for complex engineering. No extra daemon, model, subscription or forced audit sequence.

| Companion | Native name | Purpose |
|---|---|---|
| Protect | regression-scout | Verify affected neighbors and regressions |
| Deliver | director-evidence-first-delivery | Verify the real user path and release artifact |
| Align | check-intent | Check whole-request solution intent |
| Experience | check-ui-intent | Check actual interface intent and interaction |

### Deep Sweep

For a comprehensive performance or data-integrity engagement: invoke **OCTA DEEP SWEEP**. It inventories owners and boundaries, searches for repeated work, stale caches, dropped metadata, incomplete handoffs, truncation, silent errors, resource leaks and package omissions. The existing methods prove, repair and verify each material lead. [Read the field guide](skills/quadra-octa/references/deep-sweep.md).

The recon helper counts eight signal families, gives a ranked file overview, and can emit uncapped locations on demand. It rejects a missing scope and reports unreadable or untracked source rather than silently declaring success.

OCTA is not a guarantee of finding every bug. Static leads are not defects, and passing evidence is never a substitute for unexecuted tests. [Real cases](docs/REAL-CASES.md) explain what has actually been demonstrated.

## Call the suite

Use the native skill selector by its stable name:

- **OCTA CORE** (also QUADRA CORE): four core methods.
- **OCTA DEEP SWEEP**: comprehensive boundary coverage and targeted proof; no extra instrument.
- **OCTA FULL**, **QUADRA FULL** or **QUADRA OCTA FULL** — all eight available instruments, including the two intent arbiters.
- In Codex/Agent Skills syntax, invoke $quadra-octa and specify CORE, FULL, or DEEP SWEEP. Other harnesses can select the actual quadra-octa skill by name. No unverified slash-command alias is promised.

The selector is not a ninth engineering instrument. It selects appropriate methods and retains the same outcome; where the user explicitly requests each method, it gives a brief applicability disposition rather than invent unnecessary work.

## Install OCTA

**[Download Windows Setup](https://github.com/VerbalChainsaw/OCTA/releases/latest/download/OCTA-Setup-win-x64.exe)** | **[Portable Linux/macOS package](https://github.com/VerbalChainsaw/OCTA/releases/latest/download/OCTA-portable.zip)**

Open Setup, select existing agent profiles, and approve the displayed changes. The Windows x64 executable bundles Python. The portable package uses Python 3.9+; both reuse or prepare the same pinned Center Geo scanner (Node.js/npm required if missing). [Installation and troubleshooting](docs/INSTALL.md).

### Advanced source installation

All eight methods and the lightweight suite selector install together by default. Companions remain optional to **invoke**, never optional to install. Stable native names and Hermes compatibility routes are preserved. Python 3.9+ required; Windows, Linux and macOS-compatible standard-library installer.

    git clone https://github.com/VerbalChainsaw/OCTA.git
    cd OCTA
    python scripts/quadra.py verify
    python scripts/quadra.py check --target codex
    python scripts/quadra.py install --target codex
    python scripts/quadra.py install --target codex --apply
    python scripts/quadra.py verify-installed --target codex
    python scripts/quadra.py install --target claude --apply
    python scripts/quadra.py install --target deepseek --apply
    python scripts/quadra.py install --target opencode --root /verified/skills --apply
    python scripts/quadra.py install --target hermes --root /verified/profile/skills --apply
    python scripts/quadra.py install --target custom --root /verified/skills --apply

The default roots for Codex, Claude, Agents and DeepSeek are their existing user skill roots. Supply the actually configured root for OpenCode, Cline, Hermes or any other compatible host. For Hermes supply the top of the existing skill tree; categorized paths are preserved, catalog descriptions fit its short-name discovery rules, and explicit legacy alias pointers remain intact. Real duplicate implementations cause a clear stop. No profile is created by default; --create-root creates only an explicitly requested final skills directory under an existing profile. The legacy --companions flag is accepted for compatibility but no longer changes selection.

The manifest validates the exact eight method roots plus selector, all references, the ten Hermes variants and the pinned scanner artifact and lock. A dry run checks the real host, exact path conflicts and Center Geo runtime, using known positive and negative cycle fixtures outside the user's repo. No installation proceeds with a failed runtime prerequisite. Existing differing bytes are reported; --replace-existing explicitly authorizes replacing only reviewed pack-owned paths with an outside-discovery backup. Unrelated files remain intact. Roll back using python scripts/quadra.py rollback --receipt PATH; conflicts and malformed receipts fail before mutation. Version 1.1.1 validates exact distributed file paths and records a separate original transaction plan for new receipts. Use 1.1.2 or newer for rollback. Legacy format 1/2 receipts lack independent ownership evidence and remain recoverable through a single explicit, hash-bound preview. New format 3 receipts retain ordinary automatic recovery. Never hand-edit a journal or treat it as an authenticated security boundary. See the runbook for the two legacy commands.

### Center Geo runtime: included, pinned and proactively checked

The repo includes a built Center Geo 0.3.0 npm archive and the exact upstream dependency lock. It is not available as center-geo@0.3.0 from the public npm registry. Reuse an already qualified existing scanner on PATH; the preflight runs its real CLI, validates version/schema, tests a known cycle and a clean graph. It never installs dependencies silently.

If the scanner is absent, use the explicit runtime preparation step with Node.js >=20.10 and npm (this uses the registry for locked dependencies, disables lifecycle scripts, and changes only the requested prefix):

    python scripts/quadra.py prepare-geo --prefix /absolute/approved/prefix
    python scripts/quadra.py check --target codex --geo-command /absolute/approved/prefix/bin/center-geo
    python scripts/quadra.py install --target codex --geo-command /absolute/approved/prefix/bin/center-geo --apply

On Windows the launcher is bin/center-geo.cmd. Put the prepared bin directory on the actual harness's PATH if needed; the installer never changes PATH or creates a profile silently. In-place preparation will not replace unrelated binaries. Source repo and license retained; see sources.json. Python's optional jsonschema package is reported in preflight for full machine-schema checking; the bundled standard-library Center semantic validator checks contradictions even without that package.

Native listing/loaded metadata and actual model usage are distinct evidence. An unavailable, offline or unauthenticated harness is not claimed as deployed. No inference is launched by the installer.

## Verification

Run python -m unittest discover -s tests -v and python scripts/quadra.py verify. See [qualification evidence](docs/evidence/qualification-1.1.0.md) for the tested scope and [maintenance and extensions](docs/EXTENDING.md) for development. See [component provenance and licensing](docs/LICENSING.md). Scenario routing cases are a decision rubric, not claims of model inference or automatic selection. Do not conflate a fixture pass with production use.
