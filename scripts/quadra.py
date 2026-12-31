"""QUADRA portable, scoped, recoverable Agent Skills installation."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import stat
import shutil
import subprocess
import tarfile
import tempfile
import uuid

PACK = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
CORE = ("center-multigeometry", "ladder-audit", "center-audit", "codeplan2")
INTENTS = ("check-intent", "check-ui-intent")
COMPANIONS = ("regression-scout", "director-evidence-first-delivery") + INTENTS
SELECTORS = ("quadra-octa",)
ALL_SKILLS = CORE + COMPANIONS + SELECTORS
HERMES_ALIAS = "structural-risk-mapping"
GEO_VERSION = "0.3.0"
GEO_TARBALL = "runtime/center-geo-0.3.0.tgz"
GEO_LOCK = "runtime/center-geo-0.3.0.lock.json"
DEFAULTS = {"codex": ".codex/skills", "claude": ".claude/skills",
            "agents": ".agents/skills", "deepseek": ".dsh/skills"}
TARGETS = (*DEFAULTS, "hermes", "opencode", "cline", "custom")
BAD = (ValueError, OSError, KeyError, TypeError)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(root, rel):
    """Resolve a portable relative path without traversing a child symlink."""
    p = PurePosixPath(rel)
    if not rel or p.is_absolute() or any(x in ("", ".", "..") for x in p.parts) or "\\" in rel or ":" in rel or str(p) != rel:
        raise ValueError(f"invalid relative path: {rel}")
    root = root.resolve()
    out = root
    for part in p.parts:
        out = out / part
        if out.is_symlink() or (out.exists() and getattr(out.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
            raise ValueError(f"linked path refused: {out}")
        if out.exists() and not out.resolve().is_relative_to(root):
            raise ValueError(f"path escapes root: {out}")
    if not out.resolve().is_relative_to(root):
        raise ValueError(f"path escapes root: {out}")
    return out


def files(root):
    return sorted(p.relative_to(root).as_posix() for folder in ("skills", "variants", "runtime")
                  for p in (root / folder).rglob("*") if p.is_file())


def manifest(root=PACK):
    """Validate the complete versioned distribution, not just an installer subset."""
    m = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if m["format"] != 1 or tuple(m["core"]) != CORE or tuple(m["companions"]) != COMPANIONS or tuple(m.get("selectors", ())) != SELECTORS:
        raise ValueError("manifest role or format mismatch")
    if set(m["files"]) != set(files(root)):
        raise ValueError("manifest file set does not match payload")
    roots = {p.name for p in (root / "skills").iterdir() if p.is_dir()}
    if roots != set(ALL_SKILLS):
        raise ValueError("unexpected or missing skill root")
    if {p for p in m["files"] if p.startswith("variants/")} != {f"variants/hermes/{n}.md" for n in ALL_SKILLS + (HERMES_ALIAS,)} or {p for p in m["files"] if p.startswith("runtime/")} != {GEO_TARBALL, GEO_LOCK}:
        raise ValueError("unexpected or missing variant/runtime artifact")
    for rel, sha in m["files"].items():
        if digest(safe(root, rel).read_bytes()) != sha:
            raise ValueError(f"payload hash mismatch: {rel}")
    for name in ALL_SKILLS:
        text = (root / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        if not re.search(r"(?m)^name: " + re.escape(name) + r"$", text):
            raise ValueError(f"skill name mismatch: {name}")
    validate_references(root)
    for name in ALL_SKILLS + (HERMES_ALIAS,):
        variant = (root / "variants/hermes" / (name + ".md")).read_text(encoding="utf-8")
        if not re.search(r'(?m)^name: "?' + re.escape(name) + r'"?$', variant):
            raise ValueError(f"Hermes name mismatch: {name}")
        desc = re.search(r'(?m)^description: "([^"]+)"$', variant)
        if not desc or len(desc.group(1)) > 60:
            raise ValueError(f"Hermes discovery description too long: {name}")
        if name != HERMES_ALIAS:
            full = (root / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            if re.sub(r'(?m)^description: .+$', '', variant, count=1) != re.sub(r'(?m)^description: .+$', '', full, count=1):
                raise ValueError(f"Hermes body drift: {name}")
    return m


def validate_references(root):
    """Resolve bundled Markdown and explicit resource references before any host writes."""
    for name in ALL_SKILLS:
        skill = root / "skills" / name
        for path in skill.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                if link.startswith(("http:", "https:", "mailto:", "#")) or " " in link:
                    continue
                target = link.split("#")[0]
                if target and not (path.parent / target).is_file():
                    raise ValueError(f"broken skill reference: {name}/{target}")
            for ref in re.findall(r"(?<![A-Za-z0-9_./-])(?:references|assets|scripts)/[A-Za-z0-9_./-]+\.(?:md|json|yaml|py)", text):
                if not (skill / ref).is_file():
                    raise ValueError(f"missing skill resource: {name}/{ref}")


def command(name, explicit=None):
    if explicit is not None:
        p = Path(explicit).expanduser()
        if not p.is_absolute() or not p.is_file():
            raise ValueError(f"explicit {name} command must be an existing absolute file")
        return str(p.resolve())
    value = shutil.which(name)
    if not value:
        raise ValueError(f"{name} not found on PATH")
    return value


def run_tool(exe, *args, timeout=30, cwd=None):
    return subprocess.run([exe, *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=timeout)


def probe_geo(explicit=None):
    """Probe real installed scanner on a controlled cycle and clean fixture; never scan user's repo."""
    try:
        exe = command("center-geo", explicit)
        version = run_tool(exe, "--version", timeout=10)
        help_out = run_tool(exe, "--help", timeout=10)
        if version.returncode or version.stdout.strip() != GEO_VERSION or help_out.returncode or not all(x in help_out.stdout for x in ("scan", "diff", "index")):
            raise ValueError(f"expected qualified Center Geo {GEO_VERSION}; got {version.stdout.strip()!r}")
        with tempfile.TemporaryDirectory(prefix="quadra-geo-probe-") as d:
            base = Path(d)
            cycle = base / "cycle"; cycle.mkdir()
            (cycle / "a.py").write_text("from b import b\ndef a():\n    return b()\n", encoding="utf-8")
            (cycle / "b.py").write_text("from a import a\ndef b():\n    return a()\n", encoding="utf-8")
            clean = base / "clean"; clean.mkdir()
            (clean / "one.py").write_text("def f():\n    return 1\n", encoding="utf-8")
            for target, count, expected in ((cycle, 2, True), (clean, 1, False)):
                r = run_tool(exe, "scan", target, "--ci", "--format", "json", timeout=30, cwd=base)
                if r.returncode not in (0, 1):
                    raise ValueError(f"Center Geo fixture failed (exit {r.returncode})")
                data = json.loads(r.stdout)
                c = data["coverage"]
                if data["tool_version"] != GEO_VERSION or data["schema_version"] != "1.1.0" or c["files_indexed"] != count:
                    raise ValueError("Center Geo fixture version/coverage mismatch")
                hit = any(s.get("type") == "cycle_detected" for s in data["signals"])
                if hit is not expected:
                    raise ValueError("Center Geo known positive/negative cycle oracle failed")
        return {"ready": True, "command": exe, "version": GEO_VERSION, "fixtures": "cycle and clean passed"}
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as exc:
        return {"ready": False, "error": str(exc),
                "next": "Run prepare-geo --prefix <existing or explicitly chosen directory>; expose its bin on PATH or use --geo-command."}


def prepare_geo(prefix, pack=PACK):
    """Explicit installation of pinned scanner JS/WASM dependencies into a user-chosen prefix."""
    manifest(pack)
    node, npm = command("node"), command("npm")
    v = run_tool(node, "--version", timeout=10)
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", v.stdout.strip())
    if v.returncode or not match or tuple(map(int, match.groups())) < (20, 10, 0):
        raise ValueError("Center Geo requires Node.js >=20.10.0")
    p = Path(prefix).expanduser()
    if not p.is_absolute() or p.is_symlink() or not p.parent.is_dir():
        raise ValueError("explicit absolute prefix under an existing directory required")
    p = p.resolve()
    install = p / f"center-geo-{GEO_VERSION}"
    bin_dir = p / "bin"
    launcher = bin_dir / ("center-geo.cmd" if os.name == "nt" else "center-geo")
    # The wrapper uses the selected prefix relative to itself, never untrusted shell interpolation.
    if os.name == "nt":
        wrapper = ('@echo off\r\nnode "%~dp0..\\center-geo-0.3.0\\dist\\cli\\main.js" %*\r\n').encode()
    else:
        wrapper = ('#!/bin/sh\nexec node "$(dirname "$0")/../center-geo-0.3.0/dist/cli/main.js" "$@"\n').encode()
    expected = {"artifact": digest((pack/GEO_TARBALL).read_bytes()), "lock": digest((pack/GEO_LOCK).read_bytes())}
    # Check scoped directories and preimages before mutation. A known interrupted
    # preparation can recreate only its exact launcher, not replace other tools.
    if p.exists():
        safe(p, "bin")
        safe(p, f"center-geo-{GEO_VERSION}")
        safe(p, "bin/" + launcher.name)
    if launcher.exists() and (not launcher.is_file() or launcher.read_bytes() != wrapper):
        raise ValueError("existing launcher conflicts; choose a new prefix, do not overwrite")
    if install.exists():
        marker = install / ".quadra-runtime.json"
        if not marker.is_file() or json.loads(marker.read_text(encoding="utf-8")) != expected:
            raise ValueError("existing runtime conflicts; choose a new prefix, do not overwrite")
        v = run_tool(node, install/"dist/cli/main.js", "--version")
        if v.returncode or v.stdout.strip() != GEO_VERSION:
            raise ValueError("existing prepared runtime fails version check; choose a clean prefix")
        if not launcher.exists():
            atomic(launcher, wrapper)
            if os.name != "nt":
                launcher.chmod(0o755)
        result = probe_geo(str(launcher))
        if not result["ready"]:
            raise ValueError(result["error"])
        return result
    p.mkdir(exist_ok=True)
    if bin_dir.exists() and not bin_dir.is_dir():
        raise ValueError("existing bin path is not an ordinary directory")
    with tempfile.TemporaryDirectory(prefix=".quadra-geo-stage-", dir=p) as d:
        stage = Path(d) / "package"; stage.mkdir()
        with tarfile.open(pack/GEO_TARBALL, "r:gz") as tar:
            for member in tar.getmembers():
                name = PurePosixPath(member.name)
                if len(name.parts) < 2 or name.parts[0] != "package" or not member.isfile() or member.size > 5 * 1024 * 1024:
                    raise ValueError(f"unexpected artifact entry: {member.name}")
                target = safe(stage, PurePosixPath(*name.parts[1:]).as_posix())
                target.parent.mkdir(parents=True, exist_ok=True)
                with tar.extractfile(member) as source:
                    target.write_bytes(source.read())
        shutil.copyfile(pack/GEO_LOCK, stage/"package-lock.json")
        r = run_tool(npm, "ci", "--omit=dev", "--ignore-scripts", "--no-audit", "--no-fund", cwd=stage, timeout=180)
        if r.returncode:
            raise ValueError(f"pinned runtime dependency install failed (exit {r.returncode}): {r.stderr[-600:]}")
        v = run_tool(node, stage/"dist/cli/main.js", "--version")
        if v.returncode or v.stdout.strip() != GEO_VERSION:
            raise ValueError("prepared runtime version probe failed")
        (stage/".quadra-runtime.json").write_text(json.dumps({"artifact": digest((pack/GEO_TARBALL).read_bytes()), "lock": digest((pack/GEO_LOCK).read_bytes())}), encoding="utf-8")
        if install.exists() or (launcher.exists() and launcher.read_bytes() != wrapper):
            raise ValueError("runtime path changed during preparation")
        stage.rename(install)
    if not launcher.exists():
        atomic(launcher, wrapper)
    if os.name != "nt":
        launcher.chmod(0o755)
    result = probe_geo(str(launcher))
    if not result["ready"]:
        raise ValueError(f"prepared scanner not qualified: {result['error']}")
    return result | {"bin": str(bin_dir), "path_note": "Add this bin to the harness PATH or pass --geo-command explicitly."}


def target_root(target, root, allow_create=False):
    if root is None and target not in DEFAULTS:
        raise ValueError(f"{target} requires --root to name the actual configured skills directory")
    p = Path(root).expanduser() if root is not None else Path.home() / DEFAULTS[target]
    if not p.is_dir():
        if not allow_create or p.exists() or not p.parent.is_dir() or p.is_symlink():
            raise ValueError(f"skills root does not exist; select the actual profile or explicitly use --create-root: {p}")
    return p.resolve()


def skill_layout(root, target):
    """Preserve exact native skill locations, including Hermes category folders."""
    names = ALL_SKILLS
    discovered = {}
    # Actual names, not folder guesses: look for managed names at every ordinary
    # visible skill depth. A hidden backup or linked external tree is never a
    # second loaded copy. Empty direct roots are retained for deliberate setup.
    known = names + (HERMES_ALIAS,)
    if root.is_dir():
        def walk_error(exc):
            raise exc
        for base, dirs, filenames in os.walk(root, onerror=walk_error, followlinks=False):
            base = Path(base)
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("uninstalled", "node_modules")
                       and not (base/d).is_symlink()
                       and not getattr((base/d).lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)]
            if base != root and (base.name in known or "SKILL.md" in filenames):
                path = base/"SKILL.md"
                if path.is_symlink():
                    if base.name in known:
                        raise ValueError(f"linked skill entrypoint refused: {base}")
                    continue
                actual = None
                if path.is_file():
                    with path.open("rb") as f:
                        header = f.read(16384).decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
                    if header.startswith("---\n"):
                        for line in header.split("\n---",1)[0].splitlines():
                            if line.startswith("name:"):
                                actual = line[5:].partition("#")[0].strip().strip(chr(34)+chr(39))
                                break
                if actual in known and actual != base.name:
                    raise ValueError(f"duplicate or misnamed managed skill {actual} at {base}")
                if base.name in known:
                    if actual is not None and actual != base.name:
                        raise ValueError(f"unexpected native skill name {actual} at {base}")
                    rel = base.relative_to(root).as_posix()
                    safe(root, rel)
                    discovered.setdefault(base.name, []).append(base)
                    dirs[:] = []  # a skill's own reference tree is not another skill root
    for name, paths in discovered.items():
        if len(paths) > 1:
            raise ValueError(f"duplicate native skill {name}; resolve locations {paths}")
    geo = CORE[0]
    direct = discovered.get(geo, [])
    alias = discovered.get(HERMES_ALIAS, [])
    if direct and alias:
        # Existing legacy pointer is an intentional native compatibility route, not another implementation.
        pointer = direct[0] / "SKILL.md"
        legacy = pointer.is_file() and re.search(r"(?m)^\s*compatibility_target:\s*structural-risk-mapping\s*$", pointer.read_text(encoding="utf-8"))
        if target != "hermes" or not legacy:
            raise ValueError("both Center Geo aliases exist; resolve duplicate ownership before installing")
        direct = []
    result = {}
    for name in names:
        if name == geo:
            if alias:
                result[name] = alias[0].relative_to(root).as_posix()
            elif direct:
                result[name] = direct[0].relative_to(root).as_posix()
            elif target == "hermes":
                category = root / "software-development"
                result[name] = ((category if category.is_dir() else root) / HERMES_ALIAS).relative_to(root).as_posix()
            else:
                result[name] = geo
        elif discovered.get(name):
            result[name] = discovered[name][0].relative_to(root).as_posix()
        else:
            category = root / "software-development"
            result[name] = ((category if target == "hermes" and category.is_dir() else root) / name).relative_to(root).as_posix()
    for rel in result.values():
        safe(root, rel)
    return result


def selected(m, root, target, companions=False, pack=PACK):
    """All eight methods plus selector installed; preserve native aliases and existing categorized roots."""
    names = ALL_SKILLS
    layout = skill_layout(root, target)
    out = {}
    for name in names:
        prefix = f"skills/{name}/"
        installed = layout[name]
        use_alias = PurePosixPath(installed).name == HERMES_ALIAS
        for rel in sorted(m["files"]):
            if rel.startswith(prefix):
                sub = rel[len(prefix):]
                source = (f"variants/hermes/{HERMES_ALIAS if use_alias else name}.md" if sub == "SKILL.md" and (target == "hermes" or use_alias) else rel)
                data = safe(pack, source).read_bytes()
                if digest(data) != m["files"][source]:
                    raise ValueError(f"payload changed after verification: {source}")
                out[f"{installed}/{sub}"] = data
    return out


def validate_rollback_paths(root, changes, created, verify_layout=False):
    """A skill directory name alone is not evidence of installer ownership."""
    names = {name: name for name in ALL_SKILLS}
    names[HERMES_ALIAS] = CORE[0]
    allowed = {name: set() for name in ALL_SKILLS}
    for rel in manifest()["files"]:
        parts = PurePosixPath(rel).parts
        if len(parts) >= 3 and parts[0] == "skills":
            allowed[parts[1]].add(parts[2:])
    paths = [row["path"] for row in changes]
    if len(paths) != len(set(paths)):
        raise ValueError("duplicate receipt path")
    # A real transaction can change files in only one installed location for
    # each native skill, including the Hermes compatibility alias.
    roots = {}
    ancestors = set()
    for rel in paths:
        safe(root, rel)
        parts = PurePosixPath(rel).parts
        matches = [(names[part], parts[:i+1]) for i, part in enumerate(parts)
                   if part in names and parts[i+1:] in allowed[names[part]]]
        if len(matches) != 1 or any(part.startswith(".") for part in parts):
            raise ValueError(f"receipt contains non-pack file: {rel}")
        name, location = matches[0]
        if roots.setdefault(name, location) != location:
            raise ValueError(f"receipt contains duplicate skill locations: {name}")
        ancestors.update(parent.as_posix() for parent in PurePosixPath(rel).parents
                         if parent != PurePosixPath(".") and any(part in names for part in parent.parts))
    if verify_layout:
        # Older receipts lack the independently recorded original plan. Ensure
        # each surviving location matches the real native layout; a duplicate
        # or shadowed skill must be resolved before recovery.
        actual = skill_layout(root, "hermes")
        for name, location in roots.items():
            rel = PurePosixPath(*location).as_posix()
            if safe(root, rel).exists() and actual[name] != rel:
                raise ValueError(f"rollback location differs from installed layout: {rel}")
    if len(created) != len(set(created)):
        raise ValueError("duplicate created directory")
    for rel in created:
        safe(root, rel)
        if rel not in ancestors:
            raise ValueError(f"receipt contains non-pack directory: {rel}")
    return paths


def validate_rollback_journal(record, receipt, root):
    """Verify the pre-mutation plan and journal before examining live files.

    Format 3 separates the fixed plan from mutable progress. This detects
    accidental or individual-file edits, not an attacker able to rewrite both
    files. Legacy receipts remain readable with exact payload-path validation.
    """
    changes = record["changes"]
    created = record.get("created_dirs", [])
    paths = validate_rollback_paths(root, changes, created, verify_layout=record["format"] < 3)
    plan_file = safe(receipt.parent, "plan.json")
    if record["format"] == 3:
        raw = plan_file.read_bytes()
        if digest(raw) != record["plan_sha256"]:
            raise ValueError("rollback plan hash mismatch")
        expected = {"root": record["root"], "changes": changes, "created_dirs": created}
        if json.loads(raw) != expected:
            raise ValueError("rollback journal differs from original plan")
    elif plan_file.exists() or "plan_sha256" in record:
        raise ValueError("rollback receipt format downgrade refused")
    for row in changes:
        before, after = row["before"], row["after"]
        if (not isinstance(after, str) or not re.fullmatch(r"[0-9a-f]{64}", after)
                or (before is not None and (not isinstance(before, str)
                    or not re.fullmatch(r"[0-9a-f]{64}", before)))
                or before == after or row["state"] != ("absent" if before is None else "conflict")):
            raise ValueError("invalid rollback journal row")
    applied = record["applied"]
    pending = record.get("pending")
    if not isinstance(applied, list) or applied != paths[:len(applied)]:
        raise ValueError("rollback journal applied sequence mismatch")
    if pending is not None and (len(applied) == len(paths) or pending != paths[len(applied)]):
        raise ValueError("rollback journal pending sequence mismatch")
    if record["state"] == "installed" and (applied != paths or pending is not None):
        raise ValueError("installed rollback journal is incomplete")
    return set(applied) | ({pending} if pending is not None else set())


def read_existing(path):
    return path.read_bytes() if path.exists() else None


def atomic(path, data):
    """Publish a single file from the same directory after flushing its exact bytes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".quadra-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def plan(root, payload):
    """Read-only preimage inventory; apply rechecks every changed file."""
    rows = []
    for rel, blob in payload.items():
        path = safe(root, rel)
        old = read_existing(path)
        state = "absent" if old is None else ("identical" if old == blob else "conflict")
        rows.append({"path": rel, "state": state, "before": None if old is None else digest(old), "after": digest(blob)})
    return rows


def apply(root, payload, rows, replace=False):
    """Journal preimages before mutation; recover only owned changes."""
    conflicts = [r["path"] for r in rows if r["state"] == "conflict"]
    if conflicts and not replace:
        raise ValueError(f"existing different bytes: {conflicts}; inspect the plan before --replace-existing")
    changes = [r for r in rows if r["state"] != "identical"]
    created_dirs = set()
    for r in changes:
        parent = safe(root, r["path"]).parent
        while parent != root:
            if not parent.exists():
                created_dirs.add(parent.relative_to(root).as_posix())
            parent = parent.parent
    if not changes:
        return None
    # Parent is outside discovered skill tree; never write inside a skill as a backup.
    backup = root.parent / ".quadra-backups" / uuid.uuid4().hex
    if backup.resolve().is_relative_to(root):
        raise ValueError("backup would be inside skill discovery")
    if (root.parent / ".quadra-backups").is_symlink() or ((root.parent / ".quadra-backups").exists() and getattr((root.parent / ".quadra-backups").lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
        raise ValueError("linked backup root refused")
    backup.mkdir(parents=True)
    for r in changes:
        old = read_existing(safe(root, r["path"]))
        if (None if old is None else digest(old)) != r["before"]:
            raise ValueError(f"preimage changed: {r['path']}")
        if old is not None:
            b = safe(backup, "before/" + r["path"] + ".bak")
            atomic(b, old)
            if digest(b.read_bytes()) != r["before"]:
                raise ValueError("backup verification failed")
    receipt = backup / "receipt.json"
    fixed_plan = {"root": str(root), "changes": changes, "created_dirs": sorted(created_dirs)}
    plan_bytes = json.dumps(fixed_plan, indent=2).encode()
    # Save the exact original transaction before any payload file is changed.
    atomic(backup / "plan.json", plan_bytes)
    record = {"format": 3, **fixed_plan, "plan_sha256": digest(plan_bytes),
              "state": "prepared", "applied": [], "pending": None}
    atomic(receipt, json.dumps(record, indent=2).encode())
    try:
        for r in changes:
            path = safe(root, r["path"])
            old = read_existing(path)
            if (None if old is None else digest(old)) != r["before"]:
                raise ValueError(f"preimage changed: {r['path']}")
            record["pending"] = r["path"]
            atomic(receipt, json.dumps(record, indent=2).encode())
            atomic(path, payload[r["path"]])
            record["applied"].append(r["path"])
            record["pending"] = None
            atomic(receipt, json.dumps(record, indent=2).encode())
        bad = [rel for rel, data in payload.items() if read_existing(safe(root, rel)) != data]
        if bad:
            raise ValueError(f"postimage mismatch: {bad}")
        record["state"] = "installed"
        atomic(receipt, json.dumps(record, indent=2).encode())
        return str(receipt)
    except BAD:
        # Recover exactly the already-published files. Never undo a concurrent writer.
        record["state"] = "interrupted"
        atomic(receipt, json.dumps(record, indent=2).encode())
        rollback(receipt)
        raise


def rollback(receipt, *, preview=False, legacy_plan=None):
    """Restore an intact transaction without overwriting later edits.

    Legacy journals lack an independent original plan. They remain recoverable
    through one explicit preview and confirmation tied to the exact journal.
    """
    receipt = Path(receipt).resolve()
    raw_receipt = receipt.read_bytes()
    record = json.loads(raw_receipt)
    if record["format"] not in (1, 2, 3) or record["state"] not in ("installed", "interrupted", "prepared"):
        raise ValueError("not an active QUADRA install receipt")
    root = Path(record["root"]).resolve()
    if receipt.parent.parent != root.parent / ".quadra-backups" or receipt.name != "receipt.json":
        raise ValueError("receipt is not in expected backup location")
    # Recover a crash after the atomic replacement but before the journal append.
    # An unrecorded file is touched only if its current bytes are exactly the recorded postimage.
    restore = []
    # Reject every invalid path, altered plan or inconsistent journal before mutation.
    owned = validate_rollback_journal(record, receipt, root)
    for r in record["changes"]:
        if r["path"] not in owned:
            continue
        path = safe(root, r["path"])
        current = read_existing(path)
        h = None if current is None else digest(current)
        if h == r["before"]:
            continue
        if h != r["after"]:
            raise ValueError(f"rollback conflict; current bytes changed: {r['path']}")
        suffix = ".bak" if record["format"] in (2, 3) else ""
        old = None if r["before"] is None else safe(receipt.parent, "before/" + r["path"] + suffix).read_bytes()
        if old is not None and digest(old) != r["before"]:
            raise ValueError(f"backup hash mismatch: {r['path']}")
        restore.append((path, old, r["after"]))
    review = {
        "root": str(root),
        "receipt_format": record["format"],
        "receipt_sha256": digest(raw_receipt),
        "files": [{"path": path.relative_to(root).as_posix(),
                   "action": "delete" if old is None else "restore",
                   "current_sha256": after,
                   "restore_sha256": None if old is None else digest(old)}
                  for path, old, after in reversed(restore)],
        "candidate_empty_dirs": record.get("created_dirs", []),
    }
    if record["format"] < 3:
        # Without a historical independent plan, matching bytes do not prove
        # original ownership. Review the exact effects; hash-bounded approval
        # prevents a different receipt or action set from being applied later.
        token = digest(json.dumps(review, sort_keys=True, separators=(",", ":")).encode())
        review["legacy_plan_sha256"] = token
        review["warning"] = "Legacy receipt ownership is not independently authenticated. Review every planned effect."
        if not preview and legacy_plan != token:
            raise ValueError("legacy rollback requires review: run rollback --preview, confirm each effect, then pass --legacy-plan-sha256 with the reported token")
    if preview:
        return review
    if digest(receipt.read_bytes()) != review["receipt_sha256"]:
        raise ValueError("receipt changed before rollback")
    for path, old, after in reversed(restore):
        if digest(path.read_bytes()) != after:
            raise ValueError(f"concurrent change: {path}")
        if old is None:
            path.unlink()  # Only this exact pack-owned file, never the enclosing directory.
        else:
            atomic(path, old)
    # Remove only empty directories the transaction itself created. A user or
    # another installation may have populated them; leave any such directory.
    for rel in sorted(record.get("created_dirs", []), key=lambda x: (-x.count("/"), x)):
        d = safe(root, rel)
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    record["state"] = "rolled_back"
    atomic(receipt, json.dumps(record, indent=2).encode())
    return len(restore)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    prep = sub.add_parser("prepare-geo")
    prep.add_argument("--prefix", required=True)
    for name in ("check", "install", "verify-installed"):
        p = sub.add_parser(name)
        p.add_argument("--target", choices=TARGETS, required=True)
        p.add_argument("--root")
        p.add_argument("--companions", action="store_true", help="legacy compatibility; all skills are now always included")
        p.add_argument("--geo-command", help="existing absolute Center Geo launcher if not on PATH")
        if name == "install":
            p.add_argument("--apply", action="store_true")
            p.add_argument("--replace-existing", action="store_true")
            p.add_argument("--create-root", action="store_true", help="create missing skills directory under an existing profile")
    r = sub.add_parser("rollback")
    r.add_argument("--receipt", required=True)
    r.add_argument("--preview", action="store_true", help="report exact recovery effects without writing")
    r.add_argument("--legacy-plan-sha256", help="authorize the exact reviewed legacy rollback preview")
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare-geo":
            print(json.dumps(prepare_geo(args.prefix), indent=2))
            return 0
        if args.command == "rollback":
            result = rollback(args.receipt, preview=args.preview, legacy_plan=args.legacy_plan_sha256)
            print(json.dumps(result if args.preview else {"restored_files": result}, indent=2))
            return 0
        m = manifest()
        if args.command == "verify":
            print(json.dumps({"verified": True, "files": len(m["files"]), "core": list(CORE), "companions": list(COMPANIONS), "selectors": list(SELECTORS)}))
            return 0
        root = target_root(args.target, args.root, getattr(args, "create_root", False))
        payload = selected(m, root, args.target, args.companions)
        rows = plan(root, payload)
        counts = {s: sum(r["state"] == s for r in rows) for s in ("absent", "identical", "conflict")}
        runtime = probe_geo(args.geo_command)
        report = {"root": str(root), "target": args.target, "counts": counts, "rows": rows, "runtime": runtime, "complete_pack": True, "optional_jsonschema_available": importlib.util.find_spec("jsonschema") is not None}
        if args.command == "check":
            report["ready"] = runtime["ready"] and counts["conflict"] == 0
            print(json.dumps(report, indent=2))
            return 0 if report["ready"] else 1
        if args.command == "verify-installed":
            report["verified"] = counts["identical"] == len(rows) and runtime["ready"]
            print(json.dumps(report, indent=2))
            return 0 if report["verified"] else 1
        if args.apply:
            if not runtime["ready"]:
                raise ValueError("scanner prerequisite failed: " + runtime["error"] + "; " + runtime["next"])
            if not root.exists():
                root.mkdir(exist_ok=False)  # Only an explicitly requested final skill-directory component.
            report["receipt"] = apply(root, payload, rows, args.replace_existing)
            report["applied"] = True
            report["verified"] = all(r["state"] == "identical" for r in plan(root, payload))
            if not report["verified"]:
                print(json.dumps(report, indent=2))
                return 1
        else:
            report["applied"] = False
        print(json.dumps(report, indent=2))
        return 0
    except BAD + (subprocess.TimeoutExpired,) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
