# OCTA deep sweep: repeated work, stale state and silent loss

Use for an explicitly comprehensive engineering, data-integrity or performance audit.
Not a default for a local repair. No additional model, service, paid call or separate tracker.

## 1. Set the real scope and prove coverage

Pin the source revision, real entrypoints, running artifact, approved write scope and expected end result. Inventory production source by ownership and execution boundary, not by a random sample: startup/shutdown, rooms/routes, shared services, workers/timers, transport/IPC, storage/migrations, imports/exports, packaging/recovery. Account for each relevant area as examined, excluded (reason), blocked (next observation) or pending. Reuse valid evidence, distinguish static coverage from actual runtime exercise. Never claim exhausted coverage from grep or a green subset.

Optional read-only reconnaissance: run the bundled helper (from the installed selector directory: python scripts/audit-leads.py /absolute/repo --prefix src) against a Git checkout, optionally with a repo-relative source prefix. It inventories tracked source and emits a compact per-family count and highest-match file overview rather than dumping code or secrets. Run with --all-leads (prefer a narrowed prefix and a local output file) to emit every matching path and line number without a cap. Match counts are navigation hints, not severity or confidence. Store the JSON as a local generated artifact, never publish private source or logs. Lack of a match is not disproof. Read errors and unsupported file types are explicit; generated/vendored code can be excluded by the caller with reasons. The report pins HEAD and lists changed tracked paths and untracked source; untracked source, read gaps or zero scanned sources return a nonzero status. Each explicit prefix also reports selected, scanned, unsupported and failed counts; a prefix with zero readable supported files is always incomplete, even when another prefix succeeds. Investigate those paths separately before making a coverage claim. Use language-native AST, query plans, profiler, network/request counters and existing telemetry as appropriate.

## 2. Walk each ownership boundary with adversarial questions

| Lens | Discovery targets | Minimum discriminating observation |
|---|---|---|
| Reuse | repeated fetch/decode/parse/SQL/compute, duplicated per-room caches, repeated filesystem probes, large copies, full redraws, unbounded worker fan-out | same identity twice, then concurrent callers: count underlying work, CPU/memory and latency; cache hit must not block unrelated interactive work |
| Freshness | cache keys, invalidation after writes/sync/account switch, TTL, stale promises, startup skips, subscription cleanup, query projections | warm cache then mutate, reselect/switch/reopen, observe exact source version; delayed and failed refresh must not overwrite newer state |
| Metadata/provenance | normalization, DTOs, SQL projection/upsert, sparse responses, defaults, aliases, timestamps, source lineage | boundary-by-boundary field parity with null, absent, false, zero, non-ASCII, long values and partial updates; preserve honest unknowns and source observation dates |
| Handoffs | events, IPC, bulk operations, queues, cancellation/retries, cross-room changes, completion receipts | producer/consumer IDs and totals agree; reorder completions, close/reopen, fail one member, retry and confirm exactly-once or explicitly safe idempotence |
| Completeness | caps, slices, maximum page size, export serialization, early returns, pagination, field-size guards, packaging globs | at-limit and above-limit; count intended/processed/failed/remaining; full round-trip or explicit rejection/partial result, never silent truncation |
| Failure/recovery | empty catches, discarded promises, poisoned singletons, stale error UI, partial revocation, cleanup, reset/migration | inject transient/permanent failure, retry, restart; visible contextual failure, state preserved, bounded recovery, no unrelated cancellation or data deletion |
| Resource and presentation | repeated listeners, intervals, render recreation, hidden/idle work, cache growth, retained buffers, background jobs | unchanged input causes no redundant redraw, close/switch releases resource, real change still refreshes, and interactive paths and approved visuals remain intact |
| Delivery | helpers, assets, native dependencies, launcher, generated artifacts, installer and platform gaps | exact packaged output exercises normal entrypoint; report unexecuted platforms, failed and skipped tests rather than pretending they pass |

Do not solve one lens by violating another. Cache only stable, reusable work at its actual owner, bounded by bytes/count/time with explicit invalidation and account/identity separation. Never cache failure forever or evict original/user-owned data. Keep deliberate security and integrity guards; report semantics and cost of removing them.

## 3. Route and repair without ritual

Geo maps structural unknowns; use deterministic searches and measured call counts for leads that structural scans miss. Ladder isolates multiple plausible owners at producer/transport/consumer/store boundaries. Center Audit proves each specific lead against a falsifier, identifies the owner and affected neighbors, then records failing-before/passing-after or a justified disproof. CodePlan2 compares consequential mechanisms; direct obvious repairs. Regression Scout checks sibling consumers and both stale/new paths; Evidence-first and Intent verify the unchanged actual destination. UI Intent only if requested or changed UI functionality needs material acceptance. A scan match is never an automatic mutation or defect.

## 4. Close a broad sweep honestly

Use the project's existing defect/evidence record, one row per finding: ID, boundary, lens, exact source/revision, expected invariant, observed evidence, falsifier, owner, repair or retained guard, affected callers, passing-after and unresolved gap. Include the examined boundary inventory, counts by disposition (confirmed/repaired/disproved/retained/blocked), and a final changed-path and real-runtime check. Reconcile totals and explicitly state unexecuted, red or skipped tests. If the user requests comprehensive work, re-scan the changed source and look for sibling instances; preserve unique edits and verified destination. Stop when the scoped inventory and every finding are accounted for, not when a fixed number of issues is found. Broaden only for evidence or requested scope.

## Practical discriminators

- Playback or a request must not await unrelated cache eviction or background hydration.
- A sparse record must not erase retained metadata, and stale response ordering must not lose a newer draft.
- A maximum UI page size is not permission to truncate a batch or export.
- A warm runtime, missing dependency stamp, or successful build is not proof that the installed artifact includes every required helper.
- An error result must remain observable when the window closes or a different room consumes it.
