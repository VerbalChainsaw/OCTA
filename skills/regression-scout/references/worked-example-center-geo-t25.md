# Regression Scout — Worked Example (center-geo T25)

Pull this file when you want one concrete proof that `regression-scout` catches a real class of bug that a thinner "looks good" pass can miss.

## Highest-yield regression surfaces in the T25 packet

1. **Built CLI vs source-level truth**
   - source tests could stay green while `node dist/cli/main.js ...` breaks
   - any CLI, formatter, diff, report, or packaging change needed a built-artifact check

2. **Machine-readable stdout contracts**
   - `scan --format json` and `diff` were machine-consumable surfaces
   - stdout had to stay parseable by a real JSON parser
   - human commentary belonged on stderr when stdout carried the contract

3. **Report trio emission**
   - `report.json`, `report.md`, and `report.sarif` should all be written together when `--output-dir` is used
   - checking only one file could miss a writer regression in the other two

4. **Engine -> fusion -> downstream coupling**
   - a new geometry or signal type could work locally while fusion, diff, snapshots, or report writers still assumed the old shape
   - one downstream consumer check was required after engine or pipeline changes

## Worked example — T25 path-engine packet

### Change Surface

- T25 path engine landed
- CLI tests and built-path proof were green
- `diff` still claimed to emit JSON to stdout

### Regression Checks

- Built CLI path proof on a symbol-tagged fixture: pass
- Full suite + build: pass
- Standalone `diff` run with stdout piped into `JSON.parse`: fail
- STDERR/STDOUT split check on `diff`: fail

### Findings

- `diff` appended a human decision trailer to stdout after the JSON body, so the command was not actually machine-parseable despite the help text and the apparent happy-path success.

### Risk Left Open

- None in this specific contract after the stdout/stderr fix landed, but the class remains relevant for any future CLI/output change.

## What this example proves

A normal "main thing still works" verification pass would have missed the bug.
`regression-scout` catches it because it forces:

- one machine-consumer check for machine-readable output
- one built-artifact check rather than source-only trust
- one adjacent-contract check instead of stopping at the main feature

QUADRA: use only material affected checks and accepted unchanged proof. Built/artifact checks are required only when the authorized delivery claim includes them. Historical full-suite examples do not impose a quota. Separate fixture from native behavior and current contract failure from confirmed new regression. If blocked, report owner and next evidence, not a pass.
