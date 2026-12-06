"""Exercise the exact APBRA-160 MCP indexing registration and its two-file successor."""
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
BASE = "e4b41c98537b665edfb8890c868bd1eac2542baa"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-maintenance-mcp-indexing"
ISSUER = PRODUCT + "-issuance"
TASK = "tasks/APBRA-160-foundry-maintenance-mcp-indexing-20261207.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PACKET = {WRAPPER, HELPER, TASK, Path(__file__).relative_to(ROOT).as_posix()}
TOOL = "apps/foundry_maintenance_author/function_app.py"
REGRESSION = "apps/foundry_maintenance_author/tests/test_authoring_and_receipt.py"
FIX = {TOOL, REGRESSION}


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class MaintenanceIndexingScope(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="apbra-mcp-indexing-scope-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(self.root, "reset", "--hard", BASE)
        git(self.root, "switch", "-c", ISSUER, BASE)
        for name in PACKET:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, path)
        self.head = commit(self.root, PACKET, "Synthetic MCP indexing issuance")
        self.checker = runpy.run_path(self.root / CHECKER)
        self.scope = self.checker["pn"]["author_static_inventory"].__globals__

    def assert_active(self):
        context = self.checker["delivery_context"](self.root)
        self.assertEqual(check_query(self.root, self.checker, *context), [])

    def fixture_product(self):
        # Exercise pinned-path enforcement with fixture contents. Rehearse the
        # separately retained exact product patch without substituting fixture pins.
        hashes = {}
        for name in FIX:
            data = (self.root / name).read_bytes() + b"\n# Synthetic follow-on witness\n"
            (self.root / name).write_bytes(data)
            hashes[name] = hashlib.sha256(data).hexdigest()
        return hashes

    def test_registration_direct_hosted_and_ordinary(self):
        self.assert_active()
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", ISSUER, PACKET | FIX))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.assert_active()
        ordinary(self.root, BASE, self.head, 99225, ISSUER)
        self.assert_active()

    def test_unmerged_and_mixed_scopes_are_denied(self):
        self.fixture_product()
        commit(self.root, FIX, "Synthetic mixed product and registration")
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", ISSUER, PACKET | FIX))
        git(self.root, "switch", "-c", PRODUCT, self.head)
        self.fixture_product()
        commit(self.root, FIX, "Synthetic product before ordinary registration")
        with self.assertRaises(ValueError):
            self.scope["author_physical"](self.root)

    def test_product_requires_exact_issued_content_and_mode(self):
        issued = ordinary(self.root, BASE, self.head, 99225, ISSUER)
        git(self.root, "switch", "-c", PRODUCT, issued)
        hashes = self.fixture_product()
        product = commit(self.root, FIX, "Synthetic pinned HTTP binding repair")
        with self.assertRaises(ValueError):
            self.scope["author_physical"](self.root)
        with patch.dict(self.scope, INDEX_PRODUCT_PINS=hashes):
            self.assert_active()
            (self.root / TOOL).chmod(0o755)
            with self.assertRaises(ValueError):
                self.scope["author_physical"](self.root)
            (self.root / TOOL).chmod(0o644)
            hosted_checkout(self.root, issued, product)
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
                self.assert_active()
                with patch.dict(os.environ, PR_HEAD_SHA=issued):
                    self.assertTrue(check_query(self.root, self.checker, *self.checker["delivery_context"](self.root)))
            ordinary(self.root, issued, product, 99226, PRODUCT)
            self.assert_active()

    def test_wrong_authority_for_ordinary_registration(self):
        ordinary(self.root, BASE, self.head, 99225, PRODUCT)
        with self.assertRaises(ValueError):
            self.scope["author_physical"](self.root)

    def test_gitless_inventory_never_issues_authority(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory)
            for source in self.checker["repo_files"](self.root):
                target = snapshot / source.relative_to(self.root)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            self.assertEqual(self.checker["check"](snapshot)[0], [])
            for branch, paths in ((ISSUER, PACKET), (PRODUCT, FIX)):
                with self.subTest(branch=branch):
                    errors, _ = self.checker["check"](
                        snapshot, active_task_id="APBRA-160", active_branch=branch, changed_paths=paths,
                    )
                    self.assertTrue(any("not task authority" in error for error in errors), errors)
