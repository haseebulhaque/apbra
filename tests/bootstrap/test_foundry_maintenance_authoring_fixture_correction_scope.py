"""Verify the fixture and protected transition for the authoring tool."""
import hashlib
import os
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_report_documentation_scope import check_query, commit, hosted_checkout, ordinary
from test_native_invitation_release_readback import CHECKER, FROZEN, MAIN, WRAPPER, git


ROOT = Path(__file__).resolve().parents[2]
BASE = "135af2d41c6221af86c6243c023f2c66fd1d623f"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-maintenance-authoring-tool"
CORRECTION = PRODUCT + "-fixture-correction"
TASK = "tasks/APBRA-160-foundry-maintenance-authoring-fixture-correction.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PATHS = {WRAPPER, TASK, HELPER, Path(__file__).relative_to(ROOT).as_posix()}


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class MaintenanceFixtureCorrection(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-authoring-fixture-correction-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(self.root, "reset", "--hard", BASE)
        git(self.root, "switch", "-c", CORRECTION, BASE)
        for path in PATHS:
            shutil.copyfile(ROOT / path, self.root / path)
        self.head = commit(self.root, PATHS, "Synthetic maintenance fixture correction")
        self.checker = runpy.run_path(self.root / CHECKER)
        self.scope = self.checker["pn"]["author_static_inventory"].__globals__
        self.tool = set(self.scope["AUTHOR_PATHS"])

    def check_active(self):
        context = self.checker["delivery_context"](self.root)
        self.assertEqual(check_query(self.root, self.checker, *context), [])

    def fixture_tool(self, root):
        """Public fixture bytes exercise shape; the actual six blobs rehearse separately."""
        pins = {}
        for name in sorted(self.tool):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            data = b'{"fixture": true}\n' if path.suffix == ".json" else b"Synthetic fixture.\n"
            path.write_bytes(data)
            pins[name] = hashlib.sha256(data).hexdigest()
        return pins

    def test_correction_exact_preimages_and_checkout_forms(self):
        self.check_active()
        wrapper = (self.root / WRAPPER).read_bytes()
        original = git(self.root, "show", BASE + ":" + WRAPPER)
        self.assertEqual(self.scope["author_previous_wrapper"](wrapper), original)
        self.assertEqual(self.scope["maintenance_preimage"](wrapper), self.scope["maintenance_preimage"](original))
        with self.assertRaises(ValueError):
            self.scope["author_previous_wrapper"](wrapper + b"# drift\n")
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", CORRECTION, PATHS | self.tool))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=CORRECTION, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.check_active()
            with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                self.assertTrue(check_query(self.root, self.checker, *self.checker["delivery_context"](self.root)))
        ordinary(self.root, BASE, self.head, 99192, CORRECTION)
        self.check_active()

    def test_post_correction_product_only_accepts_verified_bytes_and_modes(self):
        base = ordinary(self.root, BASE, self.head, 99192, CORRECTION)
        git(self.root, "switch", "-c", PRODUCT, base)
        pins = self.fixture_tool(self.root)
        product = commit(self.root, self.tool, "Synthetic product witness")
        with self.assertRaisesRegex(ValueError, "six issued"):
            self.scope["author_physical"](self.root)
        with patch.dict(self.scope, AUTHOR_FROZEN_FILES=pins):
            self.assertEqual(self.scope["author_physical"](self.root)[:2], (base, PRODUCT))
            chosen = self.root / sorted(self.tool)[0]
            chosen.chmod(0o755)
            with self.assertRaises(ValueError):
                self.scope["author_physical"](self.root)
            chosen.chmod(0o644)
            git(self.root, "branch", "-m", PRODUCT + "-unissued")
            with self.assertRaisesRegex(ValueError, "six issued"):
                self.scope["author_physical"](self.root)
            git(self.root, "branch", "-m", PRODUCT)
            hosted_checkout(self.root, base, product)
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
                self.assertEqual(self.scope["author_physical"](self.root)[:2], (base, PRODUCT))
            ordinary(self.root, base, product, 99193, PRODUCT)
            self.assertEqual(self.scope["author_physical"](self.root)[:2], (base, None))

    def test_gitless_inventory_is_complete_plain_data_and_has_no_authority(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            for file in self.checker["repo_files"](self.root):
                path = fixture / file.relative_to(self.root)
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(file, path)
            pins = self.fixture_tool(fixture)
            audit = self.checker["check"]
            with patch.dict(self.scope, AUTHOR_FROZEN_FILES=pins):
                errors, manifest = audit(fixture)
                self.assertEqual(errors, [])
                self.assertEqual({name: manifest[name] for name in self.tool}, pins)
                for identity, branch, paths in [
                    ("APBRA-160", PRODUCT, self.tool),
                    ("APBRA-160", CORRECTION, PATHS),
                    ("APBRA-160", PRODUCT.replace("-tool", "-tool-issuance-r2"), set()),
                    ("APBRA-144", "unrelated", self.tool),
                    (self.scope["AUTHOR_INVENTORY"], "", self.tool),
                ]:
                    with self.subTest(branch=branch):
                        errors, _ = audit(fixture, active_task_id=identity, active_branch=branch, changed_paths=paths)
                        self.assertTrue(any("not task authority" in error for error in errors), errors)
                target = fixture / sorted(self.tool)[0]
                data = target.read_bytes()
                target.write_bytes(b"mutated\n")
                with self.assertRaises(ValueError):
                    self.scope["author_static_inventory"](fixture)
                target.unlink()
                with self.assertRaises(ValueError):
                    self.scope["author_static_inventory"](fixture)
                target.symlink_to(self.root / WRAPPER)
                with self.assertRaises(ValueError):
                    self.scope["author_static_inventory"](fixture)
                target.unlink()
                target.write_bytes(data)
                target.chmod(0o755)
                with self.assertRaises(ValueError):
                    self.scope["author_static_inventory"](fixture)
                target.chmod(0o644)
                target.with_name("extra").write_bytes(data)
                with self.assertRaisesRegex(ValueError, "unexpected entries"):
                    self.scope["author_static_inventory"](fixture)
