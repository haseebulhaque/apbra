"""Verify physical checkout and historical authority for the isolated tool."""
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
BASE = "473feb6a44857133774938384d5f4a87ea5d80e7"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-maintenance-authoring-tool"
ISSUER = PRODUCT + "-issuance-r2"
TASK = "tasks/APBRA-160-foundry-maintenance-authoring-tool.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PACKET = {WRAPPER, TASK, HELPER, Path(__file__).relative_to(ROOT).as_posix()}
TOOL = {
    "apps/foundry_maintenance_author/" + name
    for name in ("authoring.py", "function_app.py", "host.json", "receipt.py", "requirements.txt",
                 "tests/test_authoring_and_receipt.py")
}


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class FoundryMaintenanceAuthoringScope(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-maintenance-authoring-")
        self.addCleanup(folder.cleanup)
        self.root = root = Path(folder.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(root, "reset", "--hard", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for path in PACKET:
            shutil.copyfile(ROOT / path, root / path)
        self.issuer = commit(root, PACKET, "Synthetic maintenance authoring registration")
        self.checker = runpy.run_path(root / CHECKER)

    def check_active(self):
        checker = self.checker
        self.assertEqual(check_query(self.root, checker, *checker["delivery_context"](self.root)), [])

    def test_exact_issuance_and_predecessor(self):
        root, checker = self.root, self.checker
        wrapper = (root / WRAPPER).read_bytes()
        predecessor = git(root, "show", BASE + ":" + WRAPPER)
        self.assertEqual(checker["pn"]["maintenance_preimage"](wrapper), predecessor)
        self.assertLessEqual(len(wrapper), 262144)
        with self.assertRaises(ValueError):
            checker["pn"]["maintenance_preimage"](wrapper + b"# drift\n")
        self.check_active()
        self.assertTrue(check_query(root, checker, "APBRA-160", ISSUER, PACKET | TOOL))
        hosted_checkout(root, BASE, self.issuer)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.issuer):
            self.check_active()
            with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                self.assertTrue(check_query(root, checker, *checker["delivery_context"](root)))
        ordinary(root, BASE, self.issuer, 99190, ISSUER)
        self.check_active()

    def test_product_is_separate_and_requires_all_six_files(self):
        root, checker = self.root, self.checker
        base = ordinary(root, BASE, self.issuer, 99190, ISSUER)
        git(root, "switch", "-c", PRODUCT, base)
        one = sorted(TOOL)[0]
        for name in sorted(TOOL - {one}):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'{ "version": "2.0" }\n' if path.suffix == ".json"
                             else b"Private checkout-shape marker.\n")
        commit(root, TOOL - {one}, "Wrong incomplete synthetic scope")
        self.assertTrue(check_query(root, checker, *checker["delivery_context"](root)))
        git(root, "reset", "-q", "--soft", base)
        (root / one).write_bytes(b"Private checkout-shape marker.\n")
        product = commit(root, TOOL, "Synthetic six-file checkout witness")
        self.check_active()
        self.assertTrue(check_query(root, checker, "APBRA-160", PRODUCT, TOOL | {TASK}))
        hosted_checkout(root, base, product)
        with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
            self.check_active()
        ordinary(root, base, product, 99191, PRODUCT)
        self.check_active()

    def test_missing_or_tampered_helper_denies_authority(self):
        root, checker = self.root, self.checker
        helper = root / HELPER
        data = helper.read_bytes()
        helper.chmod(0o755)
        self.assertTrue(check_query(root, checker, "APBRA-160", ISSUER, PACKET))
        helper.chmod(0o644)
        helper.write_bytes(data + b"# drift\n")
        self.assertTrue(check_query(root, checker, "APBRA-160", ISSUER, PACKET))
        helper.unlink()
        self.assertTrue(check_query(root, checker, "APBRA-160", ISSUER, PACKET))

    def test_frozen_web_path_mode_is_checked_without_git_filemode(self):
        root, checker = self.root, self.checker
        web = root / "apps/web/src/BusinessReportJourney.tsx"
        git(root, "config", "core.filemode", "false")
        web.chmod(0o755)
        self.assertFalse(git(root, "status", "--porcelain"))
        with self.assertRaisesRegex(ValueError, "exact clean protected checkout"):
            checker["pn"]["author_physical"](root)
