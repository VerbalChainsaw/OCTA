# Runbook
Use the README install and verification commands. Plan first. Resolve conflicts before replacing. For rollback use the exact receipt path and rollback command; refuse if installed bytes changed since the receipt. Never reset a whole skill root.

## Rollback safety
Use the 1.1.2 or newer installer for rollback, including legacy format 1/2 receipts. It rejects unknown payload paths, duplicate native locations, unrelated directory entries, inconsistent journal state, changed live bytes and corrupt backups before restoring any file. New format 3 receipts store a separate plan.json with the original root, changes and created directories; receipt.json tracks progress and its plan hash. Keep both files and the backup preimages together. Do not edit either journal file or downgrade its format. The independent plan detects a mismatch or single-file edit; it is not cryptographic authentication against a filesystem owner able to rewrite the entire backup. If the record is corrupted or unverifiable, preserve it and recover from verified backups instead of forcing rollback.

### Legacy receipts (formats 1 and 2)
The older installer could not distinguish a pre-existing, identical payload file from one a modified receipt claimed to have created. Neither the filename nor the hash establishes original ownership. Review the exact proposed effects with the current installer before authorizing a legacy rollback:

    python scripts/quadra.py rollback --receipt PATH --preview
    python scripts/quadra.py rollback --receipt PATH --legacy-plan-sha256 REVIEWED_TOKEN

Only proceed after confirming each deletion/restoration and candidate empty directory is within the original transaction. The token binds that precise receipt and observed actions; changing the receipt invalidates it. If ownership is uncertain, do not approve the rollback. Use the verified original backup or repair the individual file separately. No additional gate applies to format 3 receipts; automatic interrupted-install recovery remains unchanged. A user who can rewrite both a new plan and its journal has the ability to forge both; do not present the pack as an authenticated backup or access-control service.
