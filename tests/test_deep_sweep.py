import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/quadra-octa/scripts/audit-leads.py"
spec = importlib.util.spec_from_file_location("audit_leads", SCRIPT)
audit = importlib.util.module_from_spec(spec)
# No bytecode may leak into the shipped payload.
old = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    spec.loader.exec_module(audit)
finally:
    sys.dont_write_bytecode = old


class DeepSweep(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "src").mkdir()
        (self.root / "src" / "case.js").write_text(
            "fetch('PRIVATE');\ncache.refresh();\nnormalize(metadata);\n"
            "ipcRenderer.emit('save');\nitems.slice(0, 5000);\n"
            "catch (e) {}\nsetInterval(render, 10);\nasarUnpack: ['helper.cjs'];\n",
            encoding="utf-8")
        (self.root / "src" / "photo.bin").write_bytes(b"\0")
        (self.root / "other.py").write_text("fetch('PRIVATE');", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)

    def test_all_eight_signal_families_not_source(self):
        result = audit.scan(self.root, ["src"])
        self.assertEqual(result["tracked"], 3)
        self.assertEqual(result["outside_scope"], 1)
        self.assertEqual(result["scanned"], 1)
        self.assertEqual(result["unsupported"], {".bin": 1})
        self.assertEqual(set(result["counts"]), set(audit.PATTERNS))
        self.assertTrue(all(result["counts"].values()))
        self.assertNotIn("PRIVATE", json.dumps(result))
        self.assertEqual(result["kind"], "static leads, not confirmed defects")

    def test_missing_tracked_source_fails_loudly(self):
        (self.root / "src" / "case.js").unlink()
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["read_errors"][0]["path"], "src/case.js")

    def test_rejects_invalid_scope(self):
        with self.assertRaises(ValueError):
            audit.scan(self.root, ["../other"])
        with self.assertRaises(ValueError):
            audit.scan(self.root / "src")

    def test_no_artificial_cap(self):
        (self.root / "src" / "case.js").write_text("fetch('x');\n"*6001, encoding="utf-8")
        result = audit.scan(self.root, ["src"], all_leads=True)
        self.assertEqual(result["counts"]["reuse"], 6001)
        self.assertEqual(result["leads"][-1]["line"], 6001)

    def test_unmatched_scope_is_not_success(self):
        with self.assertRaisesRegex(ValueError, "source scope"):
            audit.scan(self.root, ["wrong/source"])
        with self.assertRaisesRegex(ValueError, "source scope"):
            audit.scan(self.root, ["src", "wrong/source"])

    def test_untracked_source_explicitly_reported(self):
        (self.root / "src" / "pending.js").write_text("fetch('x')", encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root), "--prefix", "src"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["untracked_source_in_scope"], ["src/pending.js"])

    def test_compact_summary_does_not_hide_total(self):
        (self.root / "src" / "case.js").write_text("fetch('x');\n"*6001, encoding="utf-8")
        result = audit.scan(self.root, ["src"])
        self.assertEqual(result["counts"]["reuse"], 6001)
        self.assertIsNone(result["leads"])
        self.assertIn("--all-leads", result["lead_detail"])
        self.assertEqual(result["top_files"]["reuse"][0]["matches"], 6001)

    def test_mixed_prefix_uncovered_source_is_incomplete(self):
        (self.root / "engine").mkdir()
        (self.root / "engine" / "build.gradle.kts").write_text("plugins {}", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.root), "add", "engine"], check=True)
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root), "--prefix", "src", "--prefix", "engine"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        data = json.loads(result.stdout)
        self.assertEqual(data["uncovered_prefixes"], ["engine"])
        self.assertEqual(data["prefix_coverage"]["src"]["scanned"], 1)
        self.assertEqual(data["prefix_coverage"]["engine"]["unsupported"], 1)
