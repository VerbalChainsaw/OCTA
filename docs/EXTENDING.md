# Maintenance and extensions

The suite is a portable skill distribution, not an execution engine. Each method owns a distinct responsibility and evidence contract. Crosswalks are not mandatory pipelines.

## Change a skill
1. Start from the method, source provenance and routing cases. Explain the failure or decision the change improves.
2. Keep native names stable. Alter display names independently. Add only warranted optional handoffs, state the evidence they reuse, and specify when they must not run.
3. Update the matching Hermes variant (same body, shorter catalog description). Preserve the recognized Center Geo alias and native loader behavior. Keep references inside the installed skill directory.
4. Update decision cases, including a negative or unnecessary-invocation example. Receipt-schema changes require positive and deliberately invalid examples.
5. Regenerate manifest hashes for skills, variants and runtime payload; update provenance for newly imported revisions. A source hash records imported bytes, not modified suite bytes.

## Add a supported harness or method
Use the existing installer layout mapping and explicit configured root. Do not create profiles or launch model inference implicitly. Add tests for native directory structure, collision and upgrade behavior; verify actual catalog discovery before claiming adoption. For a new method, update role definitions, manifest closure, selector applicability, variants, crosswalks and test cases together. An extra method changes the suite contract; a reference or helper does not.

## Version and release
Use semantic versioning: compatible documentation and defect repairs are patch changes, additive methods or capabilities are minor changes, breaking invocation or receipt contracts are major changes. Preserve old receipt readers and stable invocation names whenever practical. Update manifest version, sources edition, README and release notes together. The pinned scanner is independently versioned. A scanner upgrade requires the exact artifact, locked dependencies, source revision, license and both live preflight oracles. Run verify, focused tests and clean install/upgrade/rollback. Qualify native discovery and report unsupported or unavailable hosts. Publish only the validated commit.

The installer uses Python standard-library modules; scanner preparation explicitly invokes Node/npm. Keep writes scoped to an approved root, hash pre/postimages and validate journals before recovery. See the [runbook](RUNBOOK.md) and [qualification](evidence/qualification-1.1.0.md).

## Windows and portable release artifacts
Run powershell -NoProfile -File scripts/build-windows.ps1 on Windows x64 with Python 3.11 available. The build creates an isolated venv with pinned dependencies, verifies the payload, packages the console wizard and carries CPython/PyInstaller notices. Package the exact tagged tree as OCTA-portable.zip; retain the version in the archive root. Hash the actual executable, portable ZIP and notices in SHA256SUMS.txt. Test the executable directly in a disposable root, independently test portable install and rollback, test a fresh pinned runtime with no scanner on PATH, and verify public asset hashes. Do not call an unsigned binary signed; macOS-native qualification needs an actual Mac.
