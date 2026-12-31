# Install OCTA

## Windows x64: guided standalone setup

1. Download **OCTA-Setup-win-x64.exe** from the [latest release](https://github.com/VerbalChainsaw/OCTA/releases/latest). Verify the included SHA256SUMS.txt if desired (PowerShell: Get-FileHash -Algorithm SHA256 .\OCTA-Setup-win-x64.exe). The executable is not code-signed; inspect its source/checksum if Windows warns. It bundles Python, so no separate Python install or Git clone is needed.
2. Open the executable. It shows existing Codex, Claude Code, Agents, DeepSeek Harness, OpenCode, Cline and Hermes skill roots that it can find. Select one or more. Nonstandard locations can be supplied explicitly with --target and --root.
3. Inspect the changes. New files install under the selected skills roots; differing pack files require explicit approval. Unrelated files are not replaced. A receipt is printed for each changed profile.
4. Center Geo must pass its real clean/cycle checks. If missing, the setup offers to prepare the pinned runtime; Node.js 20.10+ and npm are needed for this step. Install Node from [nodejs.org](https://nodejs.org/) if missing, then reopen setup. Dependencies are installed under a per-user directory using the exact lockfile, not global npm. On Windows, setup can add the runtime bin to the user PATH with your approval. Restart the host after PATH changes.
5. Restart the agent, then invoke **OCTA DEEP SWEEP**. Native skill discovery and actual model selection are separate from file installation.

## Linux, macOS, Windows ARM or source-based setup

Download and extract OCTA-portable.zip from the release. Run sh install-octa.sh (Linux/macOS) or Install-OCTA.cmd (Windows). Python 3.9+ is required; Node.js/npm only if you need to prepare Center Geo. The portable and standalone routes use the same Python installation engine. Native Windows x64 and Linux WSL are verified; macOS behavior has not been executed on an actual Mac. If the prepared bin is not on PATH, setup prints the path; add it using the shell or host's documented configuration.

## Automation, preview and rollback

    OCTA-Setup-win-x64.exe --target codex --plan
    OCTA-Setup-win-x64.exe --target codex --yes --prepare-runtime
    OCTA-Setup-win-x64.exe --target custom --root C:\path\to\skills --yes

Use the same options with sh install-octa.sh or python scripts/setup_octa.py. For a nonstandard host, give its actual skill root. --yes approves the displayed install plan, not overwriting differing files or changing PATH; use --replace-existing or Windows --add-to-path only after inspecting changes. --create-root permits creating a missing final skills directory under an existing profile. The installer does not create an agent profile or modify a shell startup file. Multiple targets may be selected; a failure reports which profiles already completed.

    OCTA-Setup-win-x64.exe --rollback "path\to\receipt.json" --plan
    OCTA-Setup-win-x64.exe --rollback "path\to\receipt.json" --yes

The same command works from the source wrapper. Keep each receipt with its backup preimages. Rollback restores only the exact changed files and refuses conflicting later edits. Legacy format 1/2 receipt recovery uses the original lower-level quadra.py rollback preview/token procedure; see RUNBOOK.md. Shared scanner preparation and explicitly approved PATH changes are separate and are not removed by a skill rollback.

Exit codes: 0 verified completed action; 1 failure/cancel; 2 an incomplete plan or an installed skill set whose scanner is not on PATH. No code downloads are executed from a GitHub branch by this installer.

See [runbook](RUNBOOK.md), [qualification](evidence/qualification-1.2.0.md), and [licensing](LICENSING.md).
