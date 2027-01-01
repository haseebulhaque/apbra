"""Check the bounded PR238 successor in disposable repositories."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_report_documentation_scope import check_query, commit, hosted_checkout, ordinary
from test_native_invitation_release_readback import CHECKER, FROZEN, MAIN, WRAPPER, git

ROOT = Path(__file__).resolve().parents[2]
BASE = "1564433f3babaea44720773e4e964f51f2f9bd76"
ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-upload-ux-registration"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-report-upload-ux"
TASK = "tasks/APBRA-160-report-upload-ux-20261231.json"
PACKET = {TASK, WRAPPER, "scripts/check_foundry_maintenance_authoring_scope.py", Path(__file__).relative_to(ROOT).as_posix()}
SESSION = "apps/api/src/apbra_api/tenant_report_session.py"
FILES = {
    SESSION,
    "apps/api/tests/test_tenant_report_session.py",
    "apps/web/src/BusinessReportJourney.tsx",
    "apps/web/src/BusinessReportJourney.test.tsx",
    "apps/web/src/durableConversation.tsx",
    "apps/web/src/durableConversation.test.tsx",
    "apps/web/e2e/private-case.spec.ts",
}


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class ReportUploadRegistration(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-upload-registration-")
        self.addCleanup(folder.cleanup)
        root = self.root = Path(folder.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN, FROZEN + ":refs/fixtures/invitation")
        git(root, "branch", "main", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for path in PACKET:
            shutil.copyfile(ROOT / path, root / path)
        self.head = commit(root, PACKET, "Synthetic upload registration")
        self.checker = runpy.run_path(root / CHECKER)
        self.rules = self.checker["pn"]

    def state(self):
        return self.rules["guide_checkout"](self.root)[:2]

    def denied(self):
        with self.assertRaises((ValueError, subprocess.CalledProcessError)):
            self.state()

    def begin_product(self):
        issued = ordinary(self.root, BASE, self.head, 99881, ISSUER)
        self.assertEqual(self.state()[1][-1], issued)
        git(self.root, "switch", "-c", PRODUCT, issued)
        self.denied()
        for name in FILES:
            path = self.root / name
            path.write_bytes(path.read_bytes() + b"\n")
        return issued

    def hosted(self, base, head, branch):
        hosted_checkout(self.root, base, head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=branch, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
            self.assertEqual(self.state()[0], branch)
            for key, wrong in (("PR_HEAD_SHA", base), ("GITHUB_HEAD_REF", "other"), ("GITHUB_BASE_REF", "other")):
                with patch.dict(os.environ, {key: wrong}):
                    self.denied()

    def test_registration_and_successor_once_in_order(self):
        self.assertEqual(self.rules["UPLOAD_PACKET"], PACKET)
        self.assertEqual(self.rules["UPLOAD_FILES"], FILES)
        self.assertEqual(json.loads((self.root / TASK).read_bytes())["allowed_paths"], sorted(FILES))
        self.assertEqual(self.state()[0], ISSUER)
        args = self.root, self.checker
        self.assertEqual(check_query(*args, "APBRA-160", ISSUER, PACKET), [])
        for issue, branch, paths in (("APBRA-85", ISSUER, PACKET), ("APBRA-160", PRODUCT, FILES),
                                     ("APBRA-160", ISSUER, PACKET | FILES)):
            self.assertTrue(check_query(*args, issue, branch, paths))
        self.hosted(BASE, self.head, ISSUER)
        issued = self.begin_product()
        child = commit(self.root, FILES, "Synthetic seven-path successor")
        self.assertEqual(check_query(*args, "APBRA-160", PRODUCT, FILES), [])
        self.assertTrue(check_query(*args, "APBRA-160", PRODUCT, FILES - {SESSION}))
        self.hosted(issued, child, PRODUCT)
        merged = ordinary(self.root, issued, child, 99882, PRODUCT)
        self.assertEqual(self.state()[1][-2:], [issued, merged])
        for branch, paths in ((ISSUER, PACKET), (PRODUCT, FILES)):
            self.assertTrue(check_query(*args, "APBRA-160", branch, paths))
        git(self.root, "switch", PRODUCT)
        self.denied()

    def test_substitution_and_wrong_parent(self):
        path = self.root / TASK
        path.write_bytes(path.read_bytes() + b"\n")
        git(self.root, "add", TASK)
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()
        path.write_bytes((ROOT / TASK).read_bytes())
        commit(self.root, {TASK}, "Right bytes but wrong parent")
        self.denied()
        ordinary(self.root, BASE, self.head, 99883, PRODUCT)
        self.denied()

    def test_missing_mixed_and_hidden_changes(self):
        self.begin_product()
        path = self.root / SESSION
        data = path.read_bytes()
        path.unlink()
        commit(self.root, FILES, "Missing product file")
        self.denied()
        path.write_bytes(data)
        git(self.root, "add", SESSION)
        git(self.root, "commit", "--amend", "--no-edit")
        self.assertEqual(self.state()[0], PRODUCT)
        for name in (SESSION, TASK, "apps/web/src/api.ts"):
            target = self.root / name
            original = target.read_bytes()
            git(self.root, "update-index", "--assume-unchanged", name)
            target.write_bytes(original + b"\n")
            self.denied()
            target.write_bytes(original)
            target.chmod(0o755)
            self.denied()
            target.chmod(0o644)
            git(self.root, "update-index", "--no-assume-unchanged", name)
        (self.root / "README.md").write_bytes(b"Unrelated change\n")
        git(self.root, "add", "README.md")
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()

    def test_static_copies_cannot_issue_or_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            snapshot = Path(folder)
            shutil.copytree(self.root, snapshot, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            for branch, paths in ((ISSUER, PACKET), (PRODUCT, FILES)):
                self.assertTrue(check_query(snapshot, self.checker, "APBRA-160", branch, paths))
