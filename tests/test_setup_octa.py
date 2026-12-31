"""Guided setup contracts; actual packaged executable is checked separately."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr
import io

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import setup_octa as setup


class GuidedSetup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.root = self.home / "skills"
        self.root.mkdir()

    def invoke(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch.object(
            setup.q, "probe_geo", return_value={"ready": True, "command": str(self.home / "center-geo")}
        ), patch.object(setup, "path_contains", return_value=True):
            result = setup.main(list(args))
        return result, out.getvalue(), err.getvalue()

    def test_discovers_existing_roots_only(self):
        (self.home / ".codex/skills").mkdir(parents=True)
        (self.home / ".claude").mkdir()
        profiles = setup.discover(self.home, {})
        self.assertEqual(profiles, [("codex", (self.home / ".codex/skills").resolve())])

    def test_plan_never_writes(self):
        code, out, _ = self.invoke("--target", "custom", "--root", str(self.root), "--plan")
        self.assertEqual(code, 0)
        self.assertIn("Read-only plan", out)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_install_upgrade_and_rollback(self):
        args = ("--target", "custom", "--root", str(self.root), "--yes")
        code, out, _ = self.invoke(*args)
        self.assertEqual(code, 0)
        receipt = next(line.split(": ", 1)[1] for line in out.splitlines() if line.startswith("Rollback receipt:"))
        self.assertTrue((self.root / "quadra-octa/references/deep-sweep.md").is_file())
        code, out, _ = self.invoke(*args)
        self.assertEqual(code, 0)
        self.assertNotIn("Rollback receipt:", out)  # Idempotence: no redundant transaction.
        code, _, _ = self.invoke("--rollback", receipt, "--yes")
        self.assertEqual(code, 0)
        self.assertFalse((self.root / "quadra-octa/SKILL.md").exists())

    def test_conflict_never_default_overwrite(self):
        existing = self.root / "quadra-octa/SKILL.md"
        existing.parent.mkdir()
        existing.write_text("user-owned", encoding="utf8")
        code, _, err = self.invoke("--target", "custom", "--root", str(self.root), "--yes")
        self.assertEqual(code, 1)
        self.assertIn("Existing files differ", err)
        self.assertEqual(existing.read_text(encoding="utf8"), "user-owned")

    def test_explicit_missing_runtime_never_installs(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(
            setup.q, "probe_geo", return_value={"ready": False, "error": "missing"}
        ):
            code = setup.main(["--target", "custom", "--root", str(self.root), "--yes"])
        self.assertEqual(code, 1)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_explicit_runtime_not_on_path_returns_incomplete_plan(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(
            setup.q, "probe_geo", return_value={"ready": True, "command": str(self.home / "center-geo")}
        ), patch.object(setup, "path_contains", return_value=False):
            code = setup.main(["--target", "custom", "--root", str(self.root), "--plan"])
        self.assertEqual(code, 2)
        self.assertEqual(list(self.root.iterdir()), [])
