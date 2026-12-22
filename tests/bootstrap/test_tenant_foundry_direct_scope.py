"""Physical release boundaries for the direct tenant Foundry connection."""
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
BASE = "6ed059636b22ab1fdab3591c20bb4eacfe9a44ab"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-tenant-foundry-direct"
ISSUER = PRODUCT + "-issuance"
TASK = "tasks/APBRA-160-tenant-foundry-direct-20261222.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PACKET = {WRAPPER, HELPER, TASK, Path(__file__).relative_to(ROOT).as_posix()}
PRODUCT_FILES = {
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/src/apbra_api/foundry_v10_report_transport.py",
    "apps/api/src/apbra_api/native_response_api.py",
    "apps/api/tests/test_tenant_foundry_direct.py",
}
TEST = "apps/api/tests/test_tenant_foundry_direct.py"
RECEIVER = "apps/api/src/apbra_api/foundry_v10_demo_receiver.py"


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class TenantFoundryDirectScope(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-tenant-direct-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(self.root, "branch", "main", BASE)
        git(self.root, "switch", "-c", ISSUER, BASE)
        for name in PACKET:
            shutil.copyfile(ROOT / name, self.root / name)
        self.head = commit(self.root, PACKET, "Synthetic tenant agent registration")
        self.checker = runpy.run_path(self.root / CHECKER)
        self.scope = self.checker["pn"]["author_static_inventory"].__globals__

    def valid(self):
        context = self.checker["delivery_context"](self.root)
        self.assertEqual(check_query(self.root, self.checker, *context), [])

    def denied(self):
        with self.assertRaises(ValueError):
            self.scope["author_physical"](self.root)

    def start_product(self):
        issued = ordinary(self.root, BASE, self.head, 99301, ISSUER)
        git(self.root, "switch", "-c", PRODUCT, issued)
        return issued

    def edit(self, names):
        # Only temporary Git witnesses. No application implementation or provider traffic.
        for name in names:
            with (self.root / name).open("ab") as source:
                source.write(b"\n# Synthetic transition witness\n")
        return commit(self.root, names, "Synthetic candidate file set")

    def test_both_candidates_direct_hosted_and_ordinary(self):
        self.valid()
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", PRODUCT, PRODUCT_FILES))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.valid()
            with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                self.denied()
        issued = self.start_product()
        product = self.edit(PRODUCT_FILES)
        self.valid()
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", ISSUER, PACKET))
        hosted_checkout(self.root, issued, product)
        with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
            self.valid()
            with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER):
                self.denied()
        released = ordinary(self.root, issued, product, 99302, PRODUCT)
        self.valid()
        git(self.root, "switch", "-c", "unissued", released)
        self.edit({RECEIVER})
        self.denied()

    def test_mixed_packet_and_unmerged_issuance(self):
        self.edit(PRODUCT_FILES)
        self.denied()
        git(self.root, "switch", "-c", PRODUCT, self.head)
        self.edit(PRODUCT_FILES)
        self.denied()

    def test_wrong_registration_branch_cannot_issue_product(self):
        ordinary(self.root, BASE, self.head, 99301, PRODUCT)
        self.denied()

    def test_partial_and_unrelated_files_denied(self):
        self.start_product()
        self.edit(PRODUCT_FILES - {TEST})
        self.denied()
        self.edit({TEST, "apps/api/src/apbra_api/model_provider.py"})
        self.denied()

    def test_stale_base_and_second_child_denied(self):
        issued = self.start_product()
        git(self.root, "commit", "--allow-empty", "-m", "Intervening update")
        git(self.root, "update-ref", MAIN, "HEAD", issued)
        self.edit(PRODUCT_FILES)
        self.denied()

    def test_product_modes_and_uncommitted_changes(self):
        self.start_product()
        self.edit(PRODUCT_FILES)
        for name in (RECEIVER, TEST):
            with self.subTest(path=name):
                path = self.root / name
                path.chmod(0o755)
                self.denied()
                path.chmod(0o644)
        (self.root / TEST).write_bytes(b"")
        self.denied()

    def test_protected_history_and_registration_tamper(self):
        self.start_product()
        self.edit({TASK})
        self.denied()
        for name in (TASK, HELPER, WRAPPER):
            with self.subTest(path=name):
                git(self.root, "restore", "--source=" + self.head, "--", TASK)
                (self.root / name).write_bytes((self.root / name).read_bytes() + b"\n")
                with self.assertRaises(ValueError):
                    self.scope["tenant_direct_task"](self.root)
                git(self.root, "restore", "--source=" + self.head, "--", name)

    def test_inventory_is_never_authority(self):
        with tempfile.TemporaryDirectory() as folder:
            snapshot = Path(folder)
            for source in self.checker["repo_files"](self.root):
                target = snapshot / source.relative_to(self.root)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            self.assertEqual(self.checker["check"](snapshot)[0], [])
            for branch, paths in ((ISSUER, PACKET), (PRODUCT, PRODUCT_FILES)):
                with self.subTest(branch=branch):
                    self.assertTrue(check_query(snapshot, self.checker, "APBRA-160", branch, paths))
