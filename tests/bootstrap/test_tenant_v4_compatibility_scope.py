"""Exercise the two distinct APBRA-160 changes on the real PR229 history."""
import hashlib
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
BASE = "c9d875b9f66f28fbc611240288ddb7343f7b5a14"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-tenant-v4-compatibility"
ISSUER = PRODUCT + "-issuance"
TASK = "tasks/APBRA-160-tenant-v4-compatibility-20261223.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PACKET = {HELPER, WRAPPER, TASK, Path(__file__).relative_to(ROOT).as_posix()}
TENANT_TEST = "apps/api/tests/test_tenant_foundry_direct.py"
TEST = "apps/api/tests/test_foundry_v10_report_transport.py"
MODEL = "apps/api/src/apbra_api/model_provider.py"
TRANSPORT = "apps/api/src/apbra_api/foundry_v10_report_transport.py"
FILES = {MODEL, TRANSPORT, TEST}
DIGEST = "74430ec58788f36551ef23cbf1731fcc7d2df69feaacd80cece84918a402dec1"


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class TenantCompatibilityScope(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="apbra-v4-compatibility-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(self.root, "branch", "main", BASE)
        git(self.root, "switch", "-c", ISSUER, BASE)
        for name in PACKET:
            shutil.copyfile(ROOT / name, self.root / name)
        self.head = commit(self.root, PACKET, "Synthetic compatibility registration")
        self.checker = runpy.run_path(self.root / CHECKER)
        self.scope = self.checker["pn"]["author_static_inventory"].__globals__
        self.assertEqual(self.scope["COMPAT_FILES"], FILES)
        self.assertEqual(self.scope["COMPAT_PACKET"], PACKET)
        self.assertEqual(hashlib.sha256((self.root / TENANT_TEST).read_bytes()).hexdigest(), DIGEST)

    def valid(self):
        query = self.checker["delivery_context"](self.root)
        self.assertEqual(check_query(self.root, self.checker, *query), [])

    def denied(self):
        with self.assertRaises(ValueError):
            self.scope["author_physical"](self.root)

    def issue(self):
        return ordinary(self.root, BASE, self.head, 99401, ISSUER)

    def change(self, paths=FILES):
        for name in paths:
            with (self.root / name).open("ab") as handle:
                handle.write(b"\n# Synthetic path witness\n")
        return commit(self.root, paths, "Synthetic scope witness")

    def hosted(self, base, head, branch):
        hosted_checkout(self.root, base, head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=branch, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
            self.valid()
            with patch.dict(os.environ, PR_HEAD_SHA=base):
                self.denied()
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT if branch == ISSUER else ISSUER):
                self.denied()

    def test_direct_hosted_and_ordinary_releases_then_replay(self):
        self.valid()
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", PRODUCT, FILES))
        self.hosted(BASE, self.head, ISSUER)
        issued = self.issue()
        self.valid()
        git(self.root, "switch", "-c", PRODUCT, issued)
        head = self.change()
        self.valid()
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", PRODUCT, FILES - {MODEL}))
        self.assertTrue(check_query(self.root, self.checker, "APBRA-85", PRODUCT, FILES))
        self.hosted(issued, head, PRODUCT)
        released = ordinary(self.root, issued, head, 99402, PRODUCT)
        self.valid()
        state = self.scope["author_physical"](self.root)
        self.assertEqual(state[5][2:5], (issued, released, None))
        git(self.root, "switch", "-C", PRODUCT, released)
        self.change()
        self.denied()

    def test_wrong_registration_merge_or_unmerged_issuer(self):
        git(self.root, "switch", "-c", PRODUCT, self.head)
        self.change()
        self.denied()
        ordinary(self.root, BASE, self.head, 99401, PRODUCT)
        self.denied()

    def test_wrong_branch_partial_mixed_and_second_child(self):
        issued = self.issue()
        git(self.root, "switch", "-c", "agent/unissued", issued)
        self.change()
        self.denied()
        git(self.root, "switch", "-c", PRODUCT, issued)
        self.change(FILES - {TEST})
        self.denied()
        self.change({TEST})
        self.denied()
        git(self.root, "switch", "-C", PRODUCT, issued)
        self.change(FILES | {"README.md"})
        self.denied()

    def test_mixed_or_partial_registration(self):
        with (self.root / MODEL).open("ab") as model:
            model.write(b"\n# Premature product\n")
        git(self.root, "add", "--", MODEL)
        git(self.root, "commit", "--amend", "--no-edit", "-q")
        self.denied()
        git(self.root, "restore", "--source=" + BASE, "--", MODEL)
        git(self.root, "add", "--", MODEL)
        git(self.root, "rm", "-q", TASK)
        git(self.root, "commit", "--amend", "--no-edit", "-q")
        self.denied()

    def test_stale_and_missing_registration_history(self):
        issued = self.issue()
        git(self.root, "switch", "-c", PRODUCT, issued)
        self.change()
        git(self.root, "update-ref", MAIN, BASE, issued)
        self.denied()
        git(self.root, "update-ref", "-d", MAIN, BASE)
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.scope["author_physical"](self.root)
        self.assertEqual(error.exception.cmd[-1], MAIN)
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", PRODUCT, FILES))

    def test_original_assertions_content_and_modes(self):
        issued = self.issue()
        git(self.root, "switch", "-c", PRODUCT, issued)
        self.change({MODEL, TRANSPORT, TENANT_TEST})
        self.denied()
        git(self.root, "switch", "-C", PRODUCT, issued)
        (self.root / TEST).write_bytes(b"# Synthetic replacement\n")
        self.change()
        self.denied()
        git(self.root, "switch", "-C", PRODUCT, issued)
        (self.root / MODEL).chmod(0o755)
        self.change()
        self.denied()

    def test_untracked_substitution_modes_and_pins(self):
        for name in PACKET | FILES | self.scope["INVENTORY_PINS"].keys():
            path = self.root / name
            original = path.read_bytes()
            with self.subTest(name=name):
                path.write_bytes(original + b"\n")
                self.denied()
                path.write_bytes(original)
                path.chmod(0o755)
                self.denied()
                path.chmod(0o644)
        path = self.root / TASK
        path.unlink()
        path.symlink_to(self.root / TEST)
        self.denied()

    def test_static_copy_has_no_selectable_compatibility_authority(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            shutil.copytree(self.root, copy, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            errors, manifest = self.checker["check"](copy)
            self.assertEqual(errors, [])
            self.assertEqual(manifest[TENANT_TEST], DIGEST)
            for branch, paths in ((ISSUER, PACKET), (PRODUCT, FILES)):
                self.assertTrue(check_query(copy, self.checker, "APBRA-160", branch, paths))
            with (copy / TRANSPORT).open("ab") as transport:
                transport.write(b"\n# Synthetic successor\n")
            self.assertEqual(self.checker["check"](copy)[0], [])
            (copy / TENANT_TEST).unlink()
            self.assertTrue(self.checker["check"](copy)[0])
            shutil.copyfile(self.root / TENANT_TEST, copy / TENANT_TEST)
            (copy / TASK).write_bytes(b"{}\n")
            self.assertTrue(self.checker["check"](copy)[0])
