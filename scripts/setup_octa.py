"""Guided OCTA setup. Reuses the verified installer and never installs a model."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys
import subprocess
import quadra as q


def discover(home=None, env=None):
    """Only list real skill roots. A known profile is not proof of enabled skills."""
    home = Path.home() if home is None else Path(home)
    env = os.environ if env is None else env
    candidates = [(name, home / rel) for name, rel in q.DEFAULTS.items()]
    candidates += [
        ("opencode", Path(env.get("XDG_CONFIG_HOME") or home / ".config") / "opencode/skills"),
        ("cline", home / ".cline/skills"),
        ("hermes", home / ".hermes/skills"),
    ]
    if env.get("HERMES_HOME"):
        candidates.append(("hermes", Path(env["HERMES_HOME"]) / "skills"))
    if env.get("LOCALAPPDATA"):
        candidates.append(("hermes", Path(env["LOCALAPPDATA"]) / "hermes/skills"))
    out = []
    for target, root in candidates:
        if root.is_dir():
            # Keep logical target names even when roots alias; the planner below
            # refuses conflicting layouts and only writes a physical root once.
            out.append((target, root.resolve()))
    return out


def select_targets(args, detected):
    """Explicit roots are never guessed; ambiguous native profiles require choice."""
    if args.root:
        if len(args.target) != 1:
            raise ValueError("--root requires exactly one --target")
        return [(args.target[0], q.target_root(args.target[0], args.root, args.create_root))]
    if args.target:
        result = []
        for target in args.target:
            matches = [(t, r) for t, r in detected if t == target]
            if not matches and target in q.DEFAULTS:
                matches = [(target, q.target_root(target, None, args.create_root))]
            if len(matches) != 1:
                raise ValueError(f"{target}: choose the exact profile with --root")
            result.extend(matches)
        return result
    if not detected:
        raise ValueError("No existing skill profiles detected. Open your agent once, or specify --target and --root.")
    if args.yes or args.plan:
        return detected
    if not sys.stdin.isatty():
        raise ValueError("Interactive setup needs a terminal; use --plan or --target ... --yes.")
    print("\nExisting skill profiles:")
    for i, (name, root) in enumerate(detected, 1):
        print(f"  {i}. {name:12} {root}")
    raw = input("Select profiles (comma-separated numbers, Enter = all, Q = quit): ").strip()
    if raw.lower() == "q":
        return []
    if not raw:
        return detected
    try:
        numbers = [int(x.strip()) for x in raw.split(",")]
        if any(n < 1 or n > len(detected) for n in numbers):
            raise ValueError
    except ValueError:
        raise ValueError("Invalid profile selection; no files changed.") from None
    return [detected[n-1] for n in dict.fromkeys(numbers)]


def prepare_plans(manifest, targets):
    """Preflight all roots before any skill writes; aliases must agree on payload."""
    planned = {}
    for name, root in targets:
        payload = q.selected(manifest, root, name)
        if root in planned:
            if payload != planned[root][1]:
                raise ValueError(f"Aliased profiles require different layouts at {root}; select one explicitly.")
            continue
        rows = q.plan(root, payload)
        planned[root] = (name, payload, rows)
    return planned


def print_plan(planned):
    for root, (name, _, rows) in planned.items():
        counts = {s: sum(r["state"] == s for r in rows) for s in ("absent", "identical", "conflict")}
        print(f"\n{name}: {root}\n  {counts['absent']} new, {counts['identical']} current, {counts['conflict']} differing")
        for row in rows:
            if row["state"] == "conflict":
                print("  Review existing:", row["path"])


def confirm(question):
    return input(question + " [y/N] ").strip().lower() in ("y", "yes")


def runtime_prefix():
    """One stable per-user runtime; avoid administrator installs and global npm."""
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "OCTA"
    return Path.home() / ".local"


def path_contains(folder):
    norm = lambda p: os.path.normcase(str(Path(p).resolve()))
    return norm(folder) in {norm(x) for x in os.environ.get("PATH", "").split(os.pathsep) if x}


def add_windows_user_path(folder):
    """Explicit opt-in: preserve the registry's original expandable path syntax."""
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
        try:
            raw, kind = winreg.QueryValueEx(key, "Path")
        except FileNotFoundError:
            raw, kind = "", winreg.REG_EXPAND_SZ
        if kind not in (winreg.REG_SZ, winreg.REG_EXPAND_SZ):
            raise ValueError("Unexpected user PATH registry type.")
        existing = [x for x in raw.split(";") if x]
        target = os.path.normcase(os.path.normpath(str(folder)))
        if target not in {os.path.normcase(os.path.normpath(os.path.expandvars(x))) for x in existing}:
            winreg.SetValueEx(key, "Path", 0, kind, ";".join(existing + [str(folder)]))
    # The running process needs this too. Future shells pick up the saved value
    # after a restart/sign-out; we do not terminate other processes.
    os.environ["PATH"] = str(folder) + os.pathsep + os.environ.get("PATH", "")


def ensure_runtime(args, interactive):
    current = q.probe_geo(args.geo_command)
    if current["ready"]:
        return current | {"path_ready": path_contains(Path(current["command"]).parent)}
    print("Center Geo is not ready:", current["error"])
    if args.plan:
        return current
    if args.geo_command:
        raise ValueError("The explicitly selected scanner failed qualification; correct it or remove --geo-command.")
    prefix = Path(args.runtime_prefix).expanduser().resolve() if args.runtime_prefix else runtime_prefix().resolve()
    if not args.prepare_runtime and not (interactive and confirm(f"Prepare pinned Center Geo at {prefix}? Uses Node.js 20.10+ and npm")):
        raise ValueError("Scanner prerequisite not installed. Use --prepare-runtime or install Node.js/npm first (https://nodejs.org/).")
    current = q.prepare_geo(str(prefix))
    folder = Path(current["command"]).parent
    print("Qualified scanner:", current["command"])
    if not path_contains(folder):
        if os.name == "nt" and (args.add_to_path or (interactive and confirm(f"Add {folder} to your user PATH?"))):
            add_windows_user_path(folder)
            print("User PATH updated; restart your agent/terminal to receive it.")
        else:
            print("IMPORTANT: expose this folder on your agent's PATH before using Center Geo:")
            print(folder)
            if os.name != "nt":
                print(f'export PATH="{folder}:$PATH"')
            print("The installer can verify the explicit executable, but future agent discovery is not yet verified.")
    return current | {"path_ready": path_contains(folder)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="OCTA guided setup (eight engineering instruments)")
    parser.add_argument("--target", action="append", choices=q.TARGETS, default=[])
    parser.add_argument("--root", help="actual skill root; use with one target")
    parser.add_argument("--plan", action="store_true", help="only inspect; no install writes")
    parser.add_argument("--yes", action="store_true", help="apply the displayed plan without prompting")
    parser.add_argument("--replace-existing", action="store_true", help="replace reviewed differing pack files with rollback backup")
    parser.add_argument("--prepare-runtime", action="store_true", help="prepare the pinned scanner if needed")
    parser.add_argument("--runtime-prefix")
    parser.add_argument("--geo-command")
    parser.add_argument("--add-to-path", action="store_true", help="Windows only: opt in to user PATH update")
    parser.add_argument("--create-root", action="store_true", help="explicitly create absent skills directory under an existing profile")
    parser.add_argument("--rollback", metavar="RECEIPT", help="undo one verified format-3 installation")
    args = parser.parse_args(argv)
    try:
        if args.add_to_path and os.name != "nt":
            raise ValueError("--add-to-path is Windows-only; follow the displayed PATH instructions on other systems.")
        if args.rollback:
            if args.plan:
                print(json.dumps(q.rollback(args.rollback, preview=True), indent=2))
                return 0
            if not args.yes and not (sys.stdin.isatty() and confirm("Restore this transaction's original files?")):
                return 1
            print("Restored files:", q.rollback(args.rollback))
            return 0
        m = q.manifest()
        print(f"\nOCTA {m['version']}  |  Map. Isolate. Prove. Decide.\nVerified distribution: {len(m['files'])} payload files.\n")
        detected = discover()
        targets = select_targets(args, detected)
        if not targets:
            print("Cancelled. No skill files changed.")
            return 1
        planned = prepare_plans(m, targets)
        print_plan(planned)
        interactive = sys.stdin.isatty() and not args.yes and not args.plan
        differs = any(r["state"] == "conflict" for _, _, rows in planned.values() for r in rows)
        replace = args.replace_existing
        if differs and not replace and interactive:
            replace = confirm("Replace only the listed OCTA files? Verified rollback backups will be written outside skills")
        if differs and not replace and not args.plan:
            raise ValueError("Existing files differ. Inspect the listed paths and explicitly approve replacement.")
        if args.plan:
            runtime = ensure_runtime(args, False)
            print("Read-only plan; scanner ready:", runtime["ready"])
            return 0 if runtime["ready"] and runtime.get("path_ready", True) and (not differs or replace) else 2
        if not args.yes and not (interactive and confirm("Install OCTA into the selected profiles?")):
            print("Cancelled. No skill files changed.")
            return 1
        runtime = ensure_runtime(args, interactive)
        if not runtime["ready"]:
            raise ValueError("Scanner prerequisite not qualified")
        completed = []
        for root, (name, payload, rows) in planned.items():
            try:
                if not root.exists():
                    if not args.create_root:
                        raise ValueError(f"Missing skill root {root}")
                    root.mkdir(exist_ok=False)
                receipt = q.apply(root, payload, rows, replace)
                if not all(r["state"] == "identical" for r in q.plan(root, payload)):
                    raise ValueError("Installed file verification failed")
                completed.append(name)
                print(f"Verified {name}: {len(payload)} files")
                if receipt:
                    print("Rollback receipt:", receipt)
            except q.BAD as exc:
                # Earlier profiles remain installed; report them rather than
                # hiding partial completion or attempting an unrelated rollback.
                raise ValueError(f"{name} failed: {exc}; completed profiles: {completed}") from exc
        print(f"\nInstalled and verified {len(completed)} profile(s). Restart your agent and invoke OCTA DEEP SWEEP.")
        print("Local files and scanner preflight are verified. Native model selection requires a real agent invocation.")
        if not runtime.get("path_ready", True):
            print("Setup incomplete: skill files are installed, but the scanner directory is not on PATH.")
            return 2
        return 0
    except q.BAD + (EOFError, KeyboardInterrupt, subprocess.TimeoutExpired) as exc:
        print(f"\nSetup stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    result = main()
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        try:
            input("\nPress Enter to close OCTA Setup.")
        except (EOFError, KeyboardInterrupt):
            pass
    raise SystemExit(result)
