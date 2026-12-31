# QUADRA OCTA 1.1.2

A second real native acceptance trial independently verified the 1.1.1 fix and uncovered the unavoidable trust gap in historical format 1/2 receipts: matching a valid pack path and hash cannot prove that the old install created that file. This patch prevents silent rollback using a plan-free legacy receipt.

- A nonmutating rollback preview shows exact files, deletion/restoration actions, and candidate empty directories.
- Legacy rollback requires the token from the exact reviewed preview. Changed receipts or actions invalidate that token.
- New format 3 installations, upgrades and interrupted recovery do not require any extra confirmation.
- All eight methods, selector, names, runtime and installed payload bytes are unchanged from 1.1.1.

Use 1.1.2 for rollback of any release. See docs/RUNBOOK.md and docs/evidence/qualification-1.1.2.md for verified scope, limits and real-case observations.
