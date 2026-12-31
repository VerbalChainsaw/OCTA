import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PACK = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("quadra", PACK / "scripts/quadra.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


class Qualification(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.root = self.home / "skills"
        self.root.mkdir()
        self.m = q.manifest()

    def payload(self, target="custom", companions=False):
        return q.selected(self.m, self.root, target, companions)

    def install(self, target="custom", companions=False, replace=False):
        payload = self.payload(target, companions)
        return q.apply(self.root, payload, q.plan(self.root, payload), replace)

    def test_manifest(self):
        self.assertEqual(len(q.CORE), 4)
        self.assertEqual(len(q.COMPANIONS), 4)
        self.assertEqual(q.SELECTORS, ("quadra-octa",))
        self.assertGreater(len(self.m["files"]), 25)

    def test_complete_pack_default_and_idempotent(self):
        p = self.payload()
        self.install()
        self.assertEqual({x.name for x in self.root.iterdir()}, set(q.ALL_SKILLS))
        self.assertTrue(all(x["state"] == "identical" for x in q.plan(self.root, p)))
        self.assertIsNone(self.install())

    def test_all_eight_and_rollback(self):
        receipt = self.install(companions=True)
        self.assertEqual({x.name for x in self.root.iterdir()}, set(q.ALL_SKILLS))
        self.assertEqual(q.rollback(receipt), len(self.payload(companions=True)))
        self.assertFalse(any(self.root.iterdir()))

    def test_conflict_is_nonmutating(self):
        f = self.root / "ladder-audit/SKILL.md"
        f.parent.mkdir()
        f.write_bytes(b"previous version")
        with self.assertRaisesRegex(ValueError, "existing different bytes"):
            self.install()
        self.assertEqual(f.read_bytes(), b"previous version")
        self.assertFalse((self.root / "center-audit").exists())

    def test_upgrade_preserves_unrelated_and_rolls_back(self):
        f = self.root / "ladder-audit/SKILL.md"
        f.parent.mkdir()
        f.write_bytes(b"previous version")
        other = f.parent / "custom-notes.md"
        other.write_bytes(b"custom notes")
        receipt = self.install(replace=True)
        self.assertEqual(f.read_bytes(), self.payload()["ladder-audit/SKILL.md"])
        self.assertEqual(other.read_bytes(), b"custom notes")
        q.rollback(receipt)
        self.assertEqual(f.read_bytes(), b"previous version")
        self.assertEqual(other.read_bytes(), b"custom notes")

    def test_rollback_refuses_drift(self):
        receipt = self.install()
        f = self.root / "ladder-audit/SKILL.md"
        f.write_bytes(b"human made newer changes")
        with self.assertRaisesRegex(ValueError, "rollback conflict"):
            q.rollback(receipt)
        self.assertEqual(f.read_bytes(), b"human made newer changes")
        self.assertTrue((self.root / "center-audit/SKILL.md").exists())

    def test_hermes_alias_and_no_duplicate(self):
        self.install(target="hermes", companions=True)
        self.assertTrue((self.root / "structural-risk-mapping/SKILL.md").is_file())
        self.assertFalse((self.root / "center-multigeometry").exists())
        (self.root / "center-multigeometry").mkdir()
        with self.assertRaisesRegex(ValueError, "both Center Geo aliases"):
            self.payload("hermes")

    def test_preserve_native_existing_alias(self):
        (self.root / "center-multigeometry").mkdir()
        self.install("hermes")
        self.assertTrue((self.root / "center-multigeometry/SKILL.md").is_file())
        self.assertFalse((self.root / "structural-risk-mapping").exists())

    def test_hermes_existing_category_layout_and_legacy_pointer(self):
        legacy = self.root / "center-multigeometry/SKILL.md"
        legacy.parent.mkdir()
        legacy.write_text("---\nname: center-multigeometry\nmetadata:\n  compatibility_target: structural-risk-mapping\n---\n", encoding="utf-8")
        category = self.root / "software-development"
        category.mkdir()
        (category / "structural-risk-mapping").mkdir()
        imports = self.root / "codex-imports"
        imports.mkdir()
        (imports / "regression-scout").mkdir()
        before = legacy.read_bytes()
        receipt = self.install("hermes")
        self.assertTrue((category / "structural-risk-mapping/SKILL.md").is_file())
        self.assertTrue((imports / "regression-scout/SKILL.md").is_file())
        self.assertEqual(legacy.read_bytes(), before)
        self.assertFalse((self.root / "regression-scout").exists())
        q.rollback(receipt)
        self.assertEqual(legacy.read_bytes(), before)

    def test_custom_and_supported_hosts(self):
        for host in q.TARGETS:
            self.assertEqual(q.target_root(host, self.root), self.root.resolve())
            p = self.payload(host)
            self.assertEqual(len({k.split("/")[0] for k in p}), 9)
        with self.assertRaisesRegex(ValueError, "requires --root"):
            q.target_root("hermes", None)

    def test_create_root_is_explicit_and_plan_is_read_only(self):
        missing = self.home / "new-skills"
        with self.assertRaises(ValueError):
            q.target_root("custom", missing)
        self.assertEqual(q.target_root("custom", missing, True), missing.resolve())
        self.assertFalse(missing.exists())
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()), patch.object(q, "probe_geo", return_value={"ready": True}):
            self.assertEqual(q.main(["install", "--target", "custom", "--root", str(missing), "--create-root", "--apply"]), 0)
        self.assertTrue((missing / "ladder-audit/SKILL.md").is_file())

    def test_relative_markdown_links(self):
        import re
        resolved = []
        for p in (PACK / "skills").rglob("*.md"):
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
                if target.startswith(("http:", "https:", "mailto:", "#")) or " " in target:
                    continue
                relative = target.split("#")[0]
                if relative:
                    self.assertTrue((p.parent / relative).exists(), f"{p}: {target}")
                    resolved.append(relative)
        self.assertGreaterEqual(len(resolved), 9)
        self.assertIn("references/execution-mode.md", resolved)
        self.assertIn("references/reverse-codeplan.md", resolved)
        resource_paths = set()
        for root in (PACK / "skills").iterdir():
            for p in root.rglob("*.md"):
                for resource in re.findall(r"(?<![A-Za-z0-9_./-])(?:references|assets)/[A-Za-z0-9_./-]+\.(?:md|json|yaml)", p.read_text(encoding="utf-8")):
                    self.assertTrue((root / resource).is_file(), f"{p}: {resource}")
                    resource_paths.add((root.name, resource))
        self.assertGreaterEqual(len(resource_paths), 21)

    def test_symlink_escape_refused_when_supported(self):
        outside = self.home / "outside"
        outside.mkdir()
        link = self.root / "ladder-audit"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as e:
            self.skipTest(f"OS denied symlink creation: {e}")
        with self.assertRaisesRegex(ValueError, "linked path refused|escapes root"):
            self.payload()
            q.plan(self.root, self.payload())
        self.assertFalse(any(outside.iterdir()))

    def test_escape_rejected(self):
        for item in ("../outside", "C:/secret", "/etc", "skill/../../escape", "x\\\\y"):
            with self.assertRaises(ValueError):
                q.safe(self.root, item)

    def test_hash_tamper_rejected(self):
        pack = self.home / "altered"
        shutil.copytree(PACK / "skills", pack / "skills")
        shutil.copytree(PACK / "variants", pack / "variants")
        shutil.copytree(PACK / "runtime", pack / "runtime")
        shutil.copyfile(PACK / "manifest.json", pack / "manifest.json")
        (pack / "skills/ladder-audit/SKILL.md").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "payload hash mismatch"):
            q.manifest(pack)

    def test_hidden_extra_payload_rejected(self):
        pack = self.home / "extra"
        shutil.copytree(PACK / "skills", pack / "skills")
        shutil.copytree(PACK / "variants", pack / "variants")
        shutil.copytree(PACK / "runtime", pack / "runtime")
        shutil.copyfile(PACK / "manifest.json", pack / "manifest.json")
        (pack / "skills/ladder-audit/extra.md").write_bytes(b"not declared")
        with self.assertRaisesRegex(ValueError, "file set"):
            q.manifest(pack)

    def test_interrupted_apply_recovers(self):
        f = self.root / "ladder-audit/SKILL.md"
        f.parent.mkdir()
        f.write_bytes(b"old known content")
        payload = self.payload()
        rows = q.plan(self.root, payload)
        real_atomic = q.atomic
        did_fail = False
        def fault(path, data):
            nonlocal did_fail
            if path == f and not did_fail:
                did_fail = True
                raise OSError("simulated locked target")
            return real_atomic(path, data)
        with patch.object(q, "atomic", side_effect=fault):
            with self.assertRaisesRegex(OSError, "simulated locked"):
                q.apply(self.root, payload, rows, replace=True)
        self.assertTrue(did_fail)
        self.assertEqual(f.read_bytes(), b"old known content")
        self.assertFalse(any(x.is_file() for x in (self.root / "center-multigeometry").rglob("*")))

    def test_edited_preimage_rejected(self):
        p = self.payload()
        rows = q.plan(self.root, p)
        f = self.root / "ladder-audit/SKILL.md"
        f.parent.mkdir()
        f.write_bytes(b"active concurrent edit")
        with self.assertRaisesRegex(ValueError, "preimage changed"):
            q.apply(self.root, p, rows, replace=True)
        self.assertEqual(f.read_bytes(), b"active concurrent edit")

    def test_default_includes_all_eight_and_legacy_flag_same(self):
        self.assertEqual(self.payload(companions=False), self.payload(companions=True))
        self.assertEqual({p.split("/")[0] for p in self.payload()}, set(q.ALL_SKILLS))

    def test_missing_runtime_blocks_before_any_writes(self):
        import contextlib, io
        with contextlib.redirect_stderr(io.StringIO()), patch.object(q, "probe_geo", return_value={"ready": False, "error": "missing scanner", "next": "prepare"}):
            self.assertEqual(q.main(["install", "--target", "custom", "--root", str(self.root), "--apply"]), 1)
        self.assertFalse(any(self.root.iterdir()))

    def test_tampered_directory_journal_does_not_partially_restore(self):
        receipt = Path(self.install())
        f = self.root / "ladder-audit/SKILL.md"
        before = f.read_bytes()
        d = json.loads(receipt.read_text(encoding="utf-8"))
        d["created_dirs"].append("outside")
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "non-pack"):
            q.rollback(receipt)
        self.assertEqual(f.read_bytes(), before)

    def test_tampered_receipt_preserves_unowned_file_even_in_skill_folder(self):
        # Reproduce the actual 1.1.0 defect for both new and legacy journals.
        for rel in ("center-audit/personal-notes.md",
                    "outside/center-audit/personal-notes.md"):
            with self.subTest(path=rel):
                with tempfile.TemporaryDirectory() as temp:
                    root = Path(temp) / "skills"
                    root.mkdir()
                    payload = q.selected(self.m, root, "custom")
                    receipt = Path(q.apply(root, payload, q.plan(root, payload)))
                    user_file = root / rel
                    user_file.parent.mkdir(parents=True, exist_ok=True)
                    user_file.write_bytes(b"user-owned notes, not distributed")
                    d = json.loads(receipt.read_text(encoding="utf-8"))
                    d["changes"].append({"path": rel, "state": "absent", "before": None,
                                         "after": q.digest(user_file.read_bytes())})
                    d["applied"].append(rel)
                    # Format 2 lacks a fixed plan; exact ownership still protects it.
                    d["format"] = 2
                    d.pop("plan_sha256")
                    (receipt.parent / "plan.json").unlink()
                    receipt.write_text(json.dumps(d), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "non-pack file"):
                        q.rollback(receipt)
                    self.assertEqual(user_file.read_bytes(), b"user-owned notes, not distributed")
                    self.assertTrue(all((root / name).read_bytes() == data
                                        for name, data in payload.items()))

    def test_fixed_plan_detects_valid_path_receipt_edits(self):
        receipt = Path(self.install())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        d["changes"][0]["before"] = "a" * 64
        d["changes"][0]["state"] = "conflict"
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differs from original plan"):
            q.rollback(receipt)
        self.assertTrue(all((self.root/name).read_bytes() == data
                            for name, data in self.payload().items()))

    def test_fixed_plan_hash_and_format_downgrade_refused(self):
        receipt = Path(self.install())
        plan = receipt.parent / "plan.json"
        original = plan.read_bytes()
        plan.write_bytes(original + b" ")
        with self.assertRaisesRegex(ValueError, "plan hash mismatch"):
            q.rollback(receipt)
        plan.write_bytes(original)
        d = json.loads(receipt.read_text(encoding="utf-8"))
        d["format"] = 2
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "format downgrade"):
            q.rollback(receipt)
        self.assertTrue(all((self.root/name).exists() for name in self.payload()))

    def test_created_directory_must_be_actual_payload_ancestor(self):
        receipt = Path(self.install())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        other = self.root / "center-audit/ordinary-empty-folder"
        other.mkdir()
        d["created_dirs"].append("center-audit/ordinary-empty-folder")
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "non-pack directory"):
            q.rollback(receipt)
        self.assertTrue(other.is_dir())
        self.assertTrue(all((self.root/name).exists() for name in self.payload()))

    def test_legacy_format_two_still_rolls_back(self):
        receipt = Path(self.install())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        d["format"] = 2
        d.pop("plan_sha256")
        (receipt.parent / "plan.json").unlink()
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "legacy rollback requires review"):
            q.rollback(receipt)
        plan = q.rollback(receipt, preview=True)
        self.assertEqual(len(plan["files"]), len(self.payload()))
        self.assertTrue(all((self.root/path).exists() for path in self.payload()))
        self.assertEqual(q.rollback(receipt, legacy_plan=plan["legacy_plan_sha256"]), len(self.payload()))
        self.assertFalse(any(self.root.iterdir()))

    def test_legacy_journal_refuses_duplicate_native_location(self):
        receipt = Path(self.install())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        outside = self.root / "outside/center-audit/SKILL.md"
        outside.parent.mkdir(parents=True)
        outside.write_bytes((self.root / "center-audit/SKILL.md").read_bytes())
        d["format"] = 2
        d.pop("plan_sha256")
        (receipt.parent / "plan.json").unlink()
        d["changes"].append({"path": "outside/center-audit/SKILL.md",
                             "state": "absent", "before": None,
                             "after": q.digest(outside.read_bytes())})
        d["applied"].append("outside/center-audit/SKILL.md")
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate skill locations"):
            q.rollback(receipt)
        self.assertTrue(outside.exists())
        self.assertTrue((self.root / "center-audit/SKILL.md").exists())

    def test_format_three_hermes_category_restores_exact_layout(self):
        category = self.root / "software-development"
        category.mkdir()
        receipt = self.install(target="hermes")
        self.assertEqual(q.rollback(receipt), len(self.payload("hermes")))
        self.assertTrue(category.is_dir())
        self.assertFalse(any(category.iterdir()))

    def test_legacy_valid_payload_forgery_cannot_silently_delete_preexisting_file(self):
        # A historical receipt cannot prove that an identical payload file was absent.
        payload = self.payload()
        rel = "center-audit/SKILL.md"
        existing = self.root / rel
        existing.parent.mkdir()
        existing.write_bytes(payload[rel])
        receipt = Path(self.install())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        self.assertNotIn(rel, [row["path"] for row in d["changes"]])
        d["format"] = 2
        d.pop("plan_sha256")
        (receipt.parent / "plan.json").unlink()
        d["changes"].append({"path": rel, "state": "absent", "before": None,
                             "after": q.digest(existing.read_bytes())})
        d["applied"].append(rel)
        receipt.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "legacy rollback requires review"):
            q.rollback(receipt)
        self.assertEqual(existing.read_bytes(), payload[rel])
        plan = q.rollback(receipt, preview=True)
        self.assertIn(rel, [f["path"] for f in plan["files"] if f["action"]=="delete"])
        self.assertEqual(existing.read_bytes(), payload[rel])

    def test_legacy_preview_token_rejects_changed_receipt(self):
        receipt = Path(self.install())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        d["format"] = 2
        d.pop("plan_sha256")
        (receipt.parent / "plan.json").unlink()
        receipt.write_text(json.dumps(d), encoding="utf-8")
        plan = q.rollback(receipt, preview=True)
        receipt.write_text(json.dumps(d,indent=2), encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"legacy rollback requires review"):
            q.rollback(receipt,legacy_plan=plan["legacy_plan_sha256"])
        self.assertTrue(all((self.root/name).exists() for name in self.payload()))

    def test_new_receipt_preview_is_nonmutating_and_unneeded_for_rollback(self):
        receipt = Path(self.install())
        plan = q.rollback(receipt,preview=True)
        self.assertNotIn("legacy_plan_sha256",plan)
        self.assertEqual(len(plan["files"]),len(self.payload()))
        self.assertTrue(all((self.root/name).exists() for name in self.payload()))
        self.assertEqual(q.rollback(receipt),len(self.payload()))

    def test_center_semantic_validator_gates_contradictory_receipts(self):
        import runpy, copy
        compare = runpy.run_path(str(PACK / "skills/center-audit/scripts/validate_receipt.py"))["check"]
        base = json.loads((PACK / "tests/fixtures/center-audit/sample-audit-output.json").read_text(encoding="utf-8"))
        drifted = json.loads((PACK / "tests/fixtures/center-audit/repair-revalidation-drifted.json").read_text(encoding="utf-8"))
        self.assertFalse(compare(base)); self.assertFalse(compare(drifted))
        mutations = [
            lambda v: (v["confirmed_defects"].clear(), v["case_file"].pop("falsifier")),
            lambda v: v.update(result="NO_DEFECT_CONFIRMED"),
            lambda v: (v.update(result="INCONCLUSIVE"), v["case_file"].pop("falsifier")),
            lambda v: v["trajectory"]["links"][0].update(proven=False),
            lambda v: v["confirmed_defects"][0]["evidence_ids"].append("E999999"),
            lambda v: v["evidence"].append(copy.deepcopy(v["evidence"][0])),
        ]
        for mutate in mutations:
            v = copy.deepcopy(base); mutate(v); self.assertTrue(compare(v))

    def test_managed_duplicate_declared_intent_name_refused(self):
        old = self.root / "managed" / "id-17" / "SKILL.md"
        old.parent.mkdir(parents=True)
        old.write_bytes(b'\xef\xbb\xbf---\r\nname: "check-ui-intent"\r\n---\r\n')
        with self.assertRaisesRegex(ValueError, "duplicate or misnamed"):
            self.payload()

    def test_payload_change_after_manifest_preflight_refused(self):
        with patch.object(q, "digest", return_value="changed"):
            with self.assertRaisesRegex(ValueError, "payload changed"):
                self.payload()

    def test_backups_unloadable_and_legacy_receipt_compatible(self):
        f = self.root / "ladder-audit/SKILL.md"
        f.parent.mkdir()
        f.write_bytes(b"old known")
        receipt = Path(self.install(replace=True))
        self.assertTrue((receipt.parent/"before/ladder-audit/SKILL.md.bak").is_file())
        self.assertFalse((receipt.parent/"before/ladder-audit/SKILL.md").exists())
        d = json.loads(receipt.read_text(encoding="utf-8"))
        (receipt.parent/"before/ladder-audit/SKILL.md.bak").rename(receipt.parent/"before/ladder-audit/SKILL.md")
        d["format"] = 1
        d.pop("plan_sha256")
        (receipt.parent / "plan.json").unlink()
        receipt.write_text(json.dumps(d),encoding="utf-8")
        plan = q.rollback(receipt, preview=True)
        q.rollback(receipt, legacy_plan=plan["legacy_plan_sha256"])
        self.assertEqual(f.read_bytes(), b"old known")

    def test_intent_contracts_do_not_force_each_other(self):
        for name in q.INTENTS:
            body = (PACK / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            for term in (*q.CORE, q.HERMES_ALIAS, *q.COMPANIONS[:2], "existing evidence", "**Missed**", "**Met**", "**Unverified**", "review-only"):
                self.assertIn(term, body)
            self.assertIn("active", body)
        for name in q.CORE + q.COMPANIONS[:2]:
            for arbiter in q.INTENTS:
                self.assertIn(arbiter,(PACK/"skills"/name/"SKILL.md").read_text(encoding="utf-8"))

    def test_selector_has_core_and_full_without_new_authority(self):
        body = (PACK/"skills/quadra-octa/SKILL.md").read_text(encoding="utf-8")
        for name in q.CORE + q.COMPANIONS:
            self.assertIn(name, body)
        for term in ("CORE", "FULL", "not a ninth", "not applicable", "No hidden repair authority"):
            self.assertIn(term, body)
        self.assertEqual(len(q.CORE + q.COMPANIONS), 8)
        self.assertIn("quadra-octa/SKILL.md", self.payload())

    def test_nonmandatory_core_crosswalk_and_references(self):
        for name in q.CORE:
            s = (PACK / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            for other in q.CORE + q.COMPANIONS:
                self.assertIn(other, s)
            self.assertIn("QUADRA routing (optional)", s)
            self.assertIn("Methods never confer new authority", s)
        s = (PACK / "skills/ladder-audit/SKILL.md").read_text(encoding="utf-8")
        for term in ("DESIGN / TRIAGE / REVIEW", "EXECUTE", "unchanged outcome", "INCONCLUSIVE", "BLOCKED", "deepest unproven", "external"):
            self.assertIn(term.lower(), s.lower())
        self.assertTrue((PACK / "skills/codeplan2/references/reverse-codeplan.md").is_file())
        self.assertTrue((PACK / "skills/ladder-audit/references/execution-mode.md").is_file())

if __name__ == "__main__":
    unittest.main()
