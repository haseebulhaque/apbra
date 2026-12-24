"""Exercise the public registration without depending on unpublished application files."""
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
BASE = "44d4c7c393ca20e6608fe5ac04bd24ffe138d15d"
ISSUER = "agent/APBRA-DEVOPS/APBRA-160-tenant-report-registration"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-tenant-report-session"
TASK = "tasks/APBRA-160-tenant-report-session-20261224.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PACKET = {TASK, HELPER, WRAPPER, Path(__file__).relative_to(ROOT).as_posix()}
FILES = {
    "apps/api/src/apbra_api/api.py",
    "apps/api/src/apbra_api/request_outputs.py",
    "apps/api/src/apbra_api/tenant_report_session.py",
    "apps/api/tests/test_tenant_report_session.py",
    "apps/web/src/BusinessReportJourney.test.tsx",
    "apps/web/src/BusinessReportJourney.tsx",
    "apps/web/src/api.ts",
    "apps/web/src/privateCases.test.tsx",
    "apps/web/src/privateCases.tsx",
}


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class TenantReportRegistration(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="apbra-session-registration-")
        self.addCleanup(directory.cleanup)
        root = self.root = Path(directory.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN, FROZEN + ":refs/fixtures/invitation")
        git(root, "branch", "main", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for name in PACKET:
            shutil.copyfile(ROOT / name, root / name)
        self.head = commit(root, PACKET, "Synthetic session registration")
        self.checker = runpy.run_path(root / CHECKER)
        self.rules = self.checker["pn"]

    def state(self):
        return self.rules["guide_checkout"](self.root)[:2]

    def denied(self):
        with self.assertRaises((ValueError, subprocess.CalledProcessError)):
            self.state()

    def test_direct_hosted_merge_and_consumption(self):
        self.assertEqual(self.rules["SESSION_PACKET"], PACKET)
        self.assertEqual(self.rules["SESSION_FILES"], FILES)
        self.assertEqual(json.loads((self.root / TASK).read_bytes())["allowed_paths"], sorted(FILES))
        self.assertEqual(self.state()[0], ISSUER)
        args = self.root, self.checker
        self.assertEqual(check_query(*args, "APBRA-160", ISSUER, PACKET), [])
        for issue, branch, paths in (
                ("APBRA-85", ISSUER, PACKET), ("APBRA-160", PRODUCT, FILES),
                ("APBRA-160", ISSUER, PACKET - {TASK}), ("APBRA-160", ISSUER, PACKET | FILES)):
            with self.subTest(issue=issue, branch=branch, count=len(paths)):
                self.assertTrue(check_query(*args, issue, branch, paths))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.assertEqual(self.state()[0], ISSUER)
            for key, value in (("GITHUB_HEAD_REF", PRODUCT), ("PR_HEAD_SHA", BASE), ("GITHUB_BASE_REF", "wrong")):
                with patch.dict(os.environ, {key: value}):
                    self.denied()
        issued = ordinary(self.root, BASE, self.head, 99731, ISSUER)
        self.assertEqual(self.state()[1][-1], issued)
        self.assertTrue(check_query(*args, "APBRA-160", ISSUER, PACKET))
        git(self.root, "switch", "-c", PRODUCT, issued)
        for name in FILES:
            (self.root / name).write_bytes(b"Unreviewed substitution\n")
        child = commit(self.root, FILES, "Wrong bytes with exact paths")
        self.denied()
        hosted_checkout(self.root, issued, child)
        with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=child):
            self.denied()
        ordinary(self.root, issued, child, 99732, PRODUCT)
        self.denied()

    def test_premature_mixed_and_wrong_parent(self):
        git(self.root, "switch", "-c", PRODUCT, BASE)
        for name in FILES:
            (self.root / name).write_bytes(b"Premature\n")
        commit(self.root, FILES, "Premature")
        self.denied()
        git(self.root, "switch", ISSUER)
        (self.root / "README.md").write_bytes(b"Unrelated\n")
        git(self.root, "add", "README.md")
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()
        git(self.root, "restore", "--source", BASE, "--", "README.md")
        commit(self.root, {"README.md"}, "Right tree but wrong parent")
        self.denied()

    def test_disk_index_and_modes(self):
        for name in PACKET | {"README.md", self.rules["COPY_FIXTURE_RECEIVER"]}:
            with self.subTest(path=name):
                path = self.root / name
                data = path.read_bytes()
                git(self.root, "update-index", "--assume-unchanged", name)
                path.write_bytes(data + b"\n")
                self.denied()
                path.write_bytes(data)
                path.chmod(0o755)
                self.denied()
                path.chmod(0o644)
                path.unlink()
                path.symlink_to("unexpected")
                self.denied()
                path.unlink()
                path.write_bytes(data)
                git(self.root, "update-index", "--no-assume-unchanged", name)
        self.assertEqual(self.state()[0], ISSUER)
        git(self.root, "update-ref", "-d", MAIN)
        self.denied()

    def test_substituted_registration_and_wrong_merge(self):
        path = self.root / TASK
        path.write_bytes(path.read_bytes() + b"\n")
        git(self.root, "add", TASK)
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()
        ordinary(self.root, BASE, self.head, 99733, PRODUCT)
        self.denied()

    def test_static_inventory_never_issues_a_task(self):
        additions = {"apps/api/src/apbra_api/tenant_report_session.py",
                     "apps/api/tests/test_tenant_report_session.py"}
        self.assertEqual(self.rules["SESSION_ADDITIONS"], additions)
        with tempfile.TemporaryDirectory() as folder:
            snapshot = Path(folder)
            shutil.copytree(self.root, snapshot, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            for branch, paths in ((ISSUER, PACKET), (PRODUCT, FILES)):
                self.assertTrue(check_query(snapshot, self.checker, "APBRA-160", branch, paths))
            for name in additions:
                (snapshot / name).write_bytes(b"Unreviewed static file\n")
            for kind in ("altered", "executable", "symlink", "missing"):
                with self.subTest(kind=kind):
                    file = snapshot / sorted(additions)[0]
                    if kind == "executable":
                        file.chmod(0o755)
                    if kind == "symlink":
                        file.unlink()
                        file.symlink_to(snapshot / TASK)
                    if kind == "missing":
                        file.unlink()
                    faults, _ = self.checker["check"](snapshot)
                    self.assertTrue(any("report session inventory" in error for error in faults), faults)
