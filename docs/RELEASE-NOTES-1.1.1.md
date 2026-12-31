# QUADRA OCTA 1.1.1

Safety and focused-audit refinement. Supersedes 1.1.0 for installation and rollback.

- Fixed an actual rollback defect: directory names alone were treated as file ownership. Validate the exact bundled payload paths, native skill layout for legacy journals, eligible directory ancestors, hashes and journal order before restoring any file.
- New receipts record an independent original plan and hash; reject altered journals and format downgrades. Legacy formats 1/2 remain readable. The plan is not a cryptographic security boundary against an owner able to rewrite all backup files.
- Focused audit and selector instructions now load only the necessary skill and references; formal audit machinery remains available when justified.

All eight methods and suite selector remain included, native names unchanged. Use this release for existing or new rollback operations. See the runbook and real-case evidence for boundaries.
