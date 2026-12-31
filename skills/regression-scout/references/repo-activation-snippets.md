# Regression Scout — Repo Activation Snippets

Pull this file when wiring `regression-scout` into a repo's `AGENTS.md`, `CLAUDE.md`, or other plain-English agent guidance.

## Generic repo snippet

```md
When the user explicitly requests adjacent-regression checking, load `regression-scout` after the main change has appropriate verification. Ordinary implementation verification remains part of the task and does not automatically invoke this optional lens.

Use it when the change touched shared helpers, CLI output, config/defaulting, report shape, build/package surfaces, parsers/adapters, or any flow where the real risk is adjacent breakage rather than the main fix itself.
```

## Stronger CLI / contract snippet

```md
If the requested regression pass concerns stdout/stderr shape, JSON/report contracts, exit codes, or generated output files, exercise the actual changed machine consumer. Exercise the built artifact when the authorized completion claim includes build or package behavior.
```

## Shared-helper / sibling-flow snippet

```md
If a fix landed in a shared helper, adapter, serializer, parser, or mapper, the regression pass must exercise at least one sibling caller in addition to the main feature path.
```

## Minimal acceptance bar

A useful activation note preserves these distinctions:

- bounded adjacent-regression checking
- machine-consumer proof when contracts changed
- built-artifact proof when packaging/build is part of the ship path

Name the requested trigger, concrete change surface, and evidence needed. Use risk-based selection without an arbitrary check count.

QUADRA: use only material affected checks and accepted unchanged proof. Built/artifact checks are required only when the authorized delivery claim includes them. Historical full-suite examples do not impose a quota. Separate fixture from native behavior and current contract failure from confirmed new regression. If blocked, report owner and next evidence, not a pass.
