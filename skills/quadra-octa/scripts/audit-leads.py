"""Read-only reconnaissance: enumerate Git-tracked source signals, not defects."""
import argparse
import collections
import json
from pathlib import Path
import re
import subprocess
import sys

SOURCE = {".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".py", ".go", ".rs",
          ".java", ".kt", ".cs", ".cpp", ".c", ".h", ".hpp", ".rb", ".php",
          ".swift", ".sql", ".sh", ".ps1", ".vue", ".svelte", ".html", ".css",
          ".json", ".yml", ".yaml", ".toml"}
PATTERNS = {
    "reuse": r"\b(fetch|axios|readFile(?:Sync)?|read_text|read_bytes|decodeAudioData|prepare|SELECT|JSON\.parse|JSON\.stringify|requests\.get|http\.Get)\s*[( (]",
    "freshness": r"\b(cache|memo|ttl|invalidate|refresh|stale|generation|revision|expires?|etag|useMemo|useEffect)\w*\b",
    "metadata": r"\b(normaliz\w*|serializ\w*|deserializ\w*|upsert|coalesce|projection|metadata|provenance|defaultValue|parseInt|parseFloat)\b|\?\?|\|\|\s*(?:0|false)",
    "handoff": r"\b(ipcMain|ipcRenderer|postMessage|emit|dispatch|subscribe|enqueue|dequeue|Promise\.all(?:Settled)?|abort|cancel|retry|acknowledge)\b",
    "completeness": r"\b(slice|substring|substr|truncate|limit|offset|pageSize|cursor|hasMore|maxLength|batchSize|export)\b",
    "failure": r"\b(catch|except|finally|onerror|onError|reject|throw|recover|rollback)\b|\bpass\s*$",
    "resource": r"\b(setInterval|setTimeout|requestAnimationFrame|addEventListener|removeEventListener|MutationObserver|ResizeObserver|innerHTML|replaceChildren|render|redraw|dispose|destroy|clearInterval|clearTimeout)\b",
    "delivery": r"\b(extraResources|asarUnpack|files|package_data|include_package_data|COPY|install|preflight|launcher|migration|schemaVersion)\b",
}
COMPILED = {key: re.compile(value, re.I) for key, value in PATTERNS.items()}

def scan(root, prefixes=(), all_leads=False):
    root = Path(root).resolve()
    git = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                         check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if Path(git.stdout.decode().strip()).resolve() != root:
        raise ValueError("root must be the Git checkout root")
    for prefix in prefixes:
        parts = Path(prefix.replace("\\", "/")).parts
        if not parts or Path(prefix).is_absolute() or ".." in parts or ":" in prefix:
            raise ValueError("prefix must be a repo-relative path")
    # Git supplies paths, not shell globbing. Prefix matches are literal.
    raw = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                         check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
    tracked = sorted(set(raw.decode("utf-8", "surrogateescape").split("\0")) - {""})
    normalized = [p.replace("\\", "/").rstrip("/") for p in prefixes]
    def inside(s):
        return not normalized or any(s == x or s.startswith(x + "/") for x in normalized)
    selected = [s for s in tracked if inside(s)]
    if not selected or (normalized and any(not any(s == n or s.startswith(n + "/") for s in tracked) for n in normalized)):
        raise ValueError("source scope selects no tracked paths, or a prefix is unmatched")
    def git_bytes(*args):
        return subprocess.run(["git", "-C", str(root), *args], check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
    untracked = sorted({s for s in git_bytes("ls-files", "-z", "--others", "--exclude-standard").decode("utf-8", "surrogateescape").split("\0") if s and inside(s) and Path(s).suffix.lower() in SOURCE})
    changed = sorted({s for s in git_bytes("diff", "--name-only", "-z").decode("utf-8", "surrogateescape").split("\0") if s and inside(s)} |
                     {s for s in git_bytes("diff", "--cached", "--name-only", "-z").decode("utf-8", "surrogateescape").split("\0") if s and inside(s)})
    rev = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    revision = rev.stdout.decode("ascii").strip() if rev.returncode == 0 else None
    rows, errors, unsupported, linked = [], [], collections.Counter(), []
    counts = collections.Counter()
    by_file = {key: collections.Counter() for key in PATTERNS}
    scanned = 0
    scope_status = {n: collections.Counter() for n in normalized}
    def record(path, outcome):
        for n, counts in scope_status.items():
            if path == n or path.startswith(n + "/"):
                counts[outcome] += 1
    for path in selected:
        record(path, "selected")
        file = root / path
        if file.suffix.lower() not in SOURCE:
            unsupported[file.suffix.lower() or "(none)"] += 1
            record(path, "unsupported")
            continue
        try:
            # Do not follow a tracked symlink or linked parent outside the checkout.
            if file.is_symlink() or not file.resolve().is_relative_to(root):
                linked.append(path)
                record(path, "linked_skipped")
                continue
            lines = file.read_text(encoding="utf-8-sig", errors="strict").splitlines()
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append({"path":path,"error":type(exc).__name__})
            record(path, "read_errors")
            continue
        scanned += 1
        record(path, "scanned")
        for i, line in enumerate(lines, 1):
            for key, pattern in COMPILED.items():
                if pattern.search(line):
                    if all_leads:
                        rows.append({"path":path,"line":i,"lens":key})
                    counts[key] += 1
                    by_file[key][path] += 1
    return {"kind":"static leads, not confirmed defects","revision":revision,
            "tracked_changed_in_scope":changed,"untracked_source_in_scope":untracked,
            "tracked":len(tracked),
            "selected":len(selected),"outside_scope":len(tracked)-len(selected),
            "prefix_coverage":{n:{k:c[k] for k in ("selected","scanned","unsupported","linked_skipped","read_errors")} for n,c in scope_status.items()},
            "uncovered_prefixes":[n for n,c in scope_status.items() if not c["scanned"]],
            "scanned":scanned,"unsupported":dict(unsupported),"linked_skipped":linked,
            "read_errors":errors,"counts":{k:counts[k] for k in PATTERNS},
            "lead_detail":"all" if all_leads else "summary; rerun --all-leads for every location",
            "files_with_leads":{k:len(by_file[k]) for k in PATTERNS},
            "top_files":{k:[{"path":name,"matches":n} for name,n in by_file[k].most_common(12)] for k in PATTERNS},
            "leads":rows if all_leads else None}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("--prefix", action="append", default=[])
    parser.add_argument("--all-leads", action="store_true", help="include every matched location; default is a compact overview")
    args = parser.parse_args(argv)
    try:
        result = scan(args.root, args.prefix, args.all_leads)
    except (OSError, ValueError, subprocess.CalledProcessError, UnicodeError) as exc:
        print(json.dumps({"error":str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=True))
    return 2 if result["read_errors"] or result["linked_skipped"] or result["untracked_source_in_scope"] or result["uncovered_prefixes"] or not result["scanned"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
