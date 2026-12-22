"""Regression coverage for PR227 succession and non-authorising historical copies."""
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
BASE = "57b233b309393a183e881141dc3b5dbf96ade5de"
BRANCH = "agent/APBRA-DEVOPS/APBRA-160-tenant-foundry-inventory"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-tenant-foundry-direct"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
TASK = "tasks/APBRA-160-tenant-foundry-inventory.json"
PACKET = {HELPER, WRAPPER, TASK, Path(__file__).relative_to(ROOT).as_posix()}
TEST = "apps/api/tests/test_tenant_foundry_direct.py"
DIGEST = "74430ec58788f36551ef23cbf1731fcc7d2df69feaacd80cece84918a402dec1"


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class TenantInventoryScope(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-inventory-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(self.root, "branch", "main", BASE)
        git(self.root, "switch", "-c", BRANCH, BASE)
        for name in PACKET:
            shutil.copyfile(ROOT / name, self.root / name)
        self.head = commit(self.root, PACKET, "Synthetic inventory correction")
        self.checker = runpy.run_path(self.root / CHECKER)
        self.scope = self.checker["pn"]["author_static_inventory"].__globals__
        self.product = self.scope["TENANT_FILES"]
        self.assertEqual(set(self.scope["TENANT_FROZEN"]), self.product)
        self.assertEqual(self.scope["TENANT_FROZEN"][TEST], DIGEST)

    def valid(self):
        context = self.checker["delivery_context"](self.root)
        self.assertEqual(check_query(self.root, self.checker, *context), [])

    def denied(self):
        with self.assertRaises(ValueError):
            self.scope["author_physical"](self.root)

    def change(self, paths):
        for name in paths:
            with (self.root / name).open("ab") as target:
                target.write(b"\n# Synthetic witness\n")
        commit(self.root, paths, "Synthetic file substitution")

    def test_direct_hosted_and_ordinary(self):
        self.valid()
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", PRODUCT, self.product))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=BRANCH, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.valid()
            with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                self.denied()
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT):
                self.denied()
        corrected = ordinary(self.root, BASE, self.head, 99303, BRANCH)
        self.valid()
        state = self.scope["author_physical"](self.root)
        self.assertEqual(state[4][2], corrected)
        self.assertIsNone(state[1])

    def test_wrong_ordinary_branch_cannot_enable_the_product(self):
        ordinary(self.root, BASE, self.head, 99303, PRODUCT)
        self.denied()

    def test_mixed_correction_and_unmerged_product_rejected(self):
        (self.root / TEST).write_bytes(b"# Synthetic mixed scope\n")
        git(self.root, "add", "--", TEST)
        git(self.root, "commit", "--amend", "--no-edit", "-q")
        self.denied()
        git(self.root, "switch", "-c", PRODUCT, self.head)
        self.change(self.product)
        self.denied()

    def test_reject_substitution_even_with_right_paths(self):
        corrected = ordinary(self.root, BASE, self.head, 99303, BRANCH)
        git(self.root, "switch", "-c", PRODUCT, corrected)
        self.change(self.product)
        with self.assertRaisesRegex(ValueError, "four reviewed"):
            self.scope["author_physical"](self.root)

    def test_stale_and_partial_successors(self):
        corrected = ordinary(self.root, BASE, self.head, 99303, BRANCH)
        git(self.root, "switch", "-c", PRODUCT, corrected)
        self.change(self.product - {TEST})
        self.denied()
        self.change({TEST})
        self.denied()
        git(self.root, "update-ref", MAIN, "HEAD^", corrected)
        self.denied()

    def test_correction_payload_and_history_are_immutable(self):
        for name in PACKET | self.scope["TENANT_PACKET"]:
            with self.subTest(name=name):
                path = self.root / name
                content = path.read_bytes()
                path.write_bytes(content + b"\n")
                self.denied()
                path.write_bytes(content)
                path.chmod(0o755)
                self.denied()
                path.chmod(0o644)
        (self.root / WRAPPER).write_bytes(git(self.root, "show", BASE + ":" + WRAPPER))
        with self.assertRaises(ValueError):
            self.scope["tenant_inventory_task"](self.root)

    def test_historical_copy_has_no_task_authority(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory)
            for source in self.checker["repo_files"](ROOT):
                target = snapshot / source.relative_to(ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            errors, manifest = self.checker["check"](snapshot)
            self.assertEqual(errors, [])
            path = snapshot / TEST
            self.assertIn("apps/api/**", self.scope["author_task"](snapshot)["restricted_paths"])
            if path.exists():
                self.assertEqual(manifest[TEST], DIGEST)
                tenant = self.scope["tenant_direct_task"](snapshot)
                descriptor, paths = self.scope["tenant_static_regression"](snapshot, tenant)
                self.assertEqual(paths, {TEST})
                self.assertEqual(descriptor["allowed_paths"], [TEST])
                self.assertEqual(descriptor["branch"], "")
                self.assertEqual(descriptor["restricted_paths"], tenant["restricted_paths"])
                path.unlink()
                self.assertTrue(self.checker["check"](snapshot)[0])
            else:
                self.assertNotIn(TEST, manifest)
            for identity, branch, paths in (
                    ("APBRA-160", BRANCH, PACKET), ("APBRA-160", PRODUCT, self.product),
                    (self.scope["TENANT_INVENTORY"], "", {TEST})):
                with self.subTest(branch=branch):
                    self.assertTrue(check_query(snapshot, self.checker, identity, branch, paths))

    def test_historical_copy_rejects_unsafe_and_foreign_files(self):
        tenant = self.scope["tenant_direct_task"](self.root)
        path = self.root / TEST
        path.write_bytes(b"# Not the reviewed regression\n")
        for kind in ("altered", "executable", "symlink"):
            with self.subTest(kind=kind):
                if kind == "executable":
                    path.chmod(0o755)
                if kind == "symlink":
                    path.unlink()
                    path.symlink_to(self.root / TASK)
                with self.assertRaises(ValueError):
                    self.scope["tenant_static_regression"](self.root, tenant)
        path.unlink()
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory)
            shutil.copytree(self.root, snapshot, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            foreign = "apps/api/tests/test_unissued_tenant_agent.py"
            (snapshot / foreign).write_bytes(b"")
            errors, manifest = self.checker["check"](snapshot)
            self.assertIn("File outside safe bootstrap scope: " + foreign, errors)
            self.assertNotIn(foreign, manifest)
