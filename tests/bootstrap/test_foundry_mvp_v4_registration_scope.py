"""Check the registration's exact checkout and ensure it issues no product paths."""
from contextlib import contextmanager
import os
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_report_documentation_scope import check_query, commit, hosted_checkout, ordinary
from test_native_invitation_release_readback import CHECKER, FROZEN, MAIN, WRAPPER, git, ref


ROOT = Path(__file__).resolve().parents[2]
BASE = "3eb2cbbc008b8dafa357fe4bcc43805633623172"
BRANCH = "agent/APBRA-DEVOPS/APBRA-160-foundry-mvp-v4-registration"
TASK = "tasks/APBRA-160-foundry-mvp-v4-20261204.json"
PACKET = {WRAPPER, TASK, "tests/bootstrap/test_foundry_mvp_v4_registration_scope.py"}
PRODUCT_PATH = "apps/api/src/apbra_api/foundry_v10_report_transport.py"


@contextmanager
def candidate():
    with tempfile.TemporaryDirectory(prefix="apbra-foundry-mvp-v4-") as folder:
        checkout = Path(folder)
        git(checkout, "init", "-q", "-b", "main")
        git(checkout, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(checkout, "reset", "--hard", BASE)
        git(checkout, "switch", "-c", BRANCH, BASE)
        first_release = git(ROOT, "log", "--first-parent", "--diff-filter=A", "--format=%H",
                            MAIN, "--", TASK).decode().splitlines()
        for name in PACKET:
            data = (git(ROOT, "show", first_release[-1] + ":" + name) if first_release
                    else (ROOT / name).read_bytes())
            (checkout / name).write_bytes(data)
        head = commit(checkout, PACKET, "Synthetic v4 registration")
        yield checkout, head, runpy.run_path(checkout / CHECKER)


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class FoundryMvpV4Scope(unittest.TestCase):
    def test_only_exact_approved_branch_and_hosted_checkout(self):
        with candidate() as (checkout, head, checker):
            self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
            self.assertTrue(check_query(checkout, checker, "APBRA-160", BRANCH, PACKET | {PRODUCT_PATH}))
            self.assertTrue(check_query(checkout, checker, "APBRA-160", BRANCH, PACKET - {TASK}))
            hosted_checkout(checkout, BASE, head)
            with patch.dict(os.environ, GITHUB_HEAD_REF=BRANCH, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
                self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
                with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                    self.assertTrue(check_query(checkout, checker, *checker["delivery_context"](checkout)))

    def test_ordinary_release_is_registration_only(self):
        with candidate() as (checkout, head, checker):
            release = ordinary(checkout, BASE, head, 99994, BRANCH)
            self.assertEqual(ref(checkout, MAIN), release)
            self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
            git(checkout, "switch", "-c", BRANCH.replace("registration", "implementation"), release)
            with (checkout / PRODUCT_PATH).open("ab") as output:
                output.write(b"\n# Unissued scope fixture.\n")
            commit(checkout, {PRODUCT_PATH}, "Synthetic unissued product")
            self.assertTrue(check_query(checkout, checker, *checker["delivery_context"](checkout)))

    def test_malformed_packet_and_untrusted_predecessor_fail(self):
        with candidate() as (checkout, _, checker):
            registered = checker["pn"]
            original = git(checkout, "show", BASE + ":" + WRAPPER)
            path = checkout / WRAPPER
            current = path.read_bytes()
            self.assertEqual(registered["mvp_v4_prefix"](current), original)
            with self.assertRaises(ValueError):
                registered["mvp_v4_prefix"](current + b"\n# Unapproved checker bytes.\n")
            (checkout / TASK).chmod(0o755)
            with self.assertRaises(ValueError):
                registered["mvp_v4_state"](checkout)
            (checkout / TASK).chmod(0o644)
            with (checkout / TASK).open("ab") as output:
                output.write(b"\n")
            commit(checkout, {TASK}, "Synthetic registration drift")
            with self.assertRaises(ValueError):
                registered["mvp_v4_state"](checkout)

    def test_export_can_inventory_pinned_files_but_has_no_branch_authority(self):
        with candidate() as (checkout, _, checker), tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory)
            for name in git(checkout, "ls-files").decode().splitlines():
                source = snapshot / name
                source.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(checkout / name, source)
            self.assertEqual(check_query(snapshot, checker, None, None, set()), [])
            self.assertTrue(check_query(snapshot, checker, "APBRA-160", BRANCH, PACKET))
