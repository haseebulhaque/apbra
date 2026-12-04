"""Exercise exact issuance and product scope through physical Git checkouts."""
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
BASE = "75e382c2bcf2e96610950dc3273da350ded4e007"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-mvp-v4-runtime"
ISSUER = PRODUCT + "-reissue"
TASK = "tasks/APBRA-160-foundry-mvp-v4-runtime-20261204.json"
PACKET = {WRAPPER, TASK, "tests/bootstrap/test_foundry_mvp_v4_runtime_scope.py"}
PATHS = {
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/src/apbra_api/foundry_v10_report_transport.py",
    "apps/api/src/apbra_api/foundry_memory_handoff.py",
    "apps/api/src/apbra_api/model_provider.py",
    "apps/api/src/apbra_api/native_response_api.py",
    "apps/api/tests/test_foundry_v10_demo_receiver.py",
    "apps/api/tests/test_foundry_v10_report_transport.py",
    "apps/api/tests/test_foundry_memory_handoff.py",
    "apps/api/tests/test_native_response_integration.py",
}


@contextmanager
def candidate():
    with tempfile.TemporaryDirectory(prefix="apbra-v4-runtime-") as folder:
        checkout = Path(folder)
        git(checkout, "init", "-q", "-b", "main")
        git(checkout, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(checkout, "reset", "--hard", BASE)
        git(checkout, "switch", "-c", ISSUER, BASE)
        history = git(ROOT, "log", "--first-parent", "--diff-filter=A", "--format=%H",
                      MAIN, "--", TASK).decode().splitlines()
        for path in PACKET:
            data = (git(ROOT, "show", history[-1] + ":" + path) if history
                    else (ROOT / path).read_bytes())
            (checkout / path).write_bytes(data)
        head = commit(checkout, PACKET, "Synthetic runtime issuance")
        yield checkout, head, runpy.run_path(checkout / CHECKER)


def change_product(checkout):
    for path in PATHS:
        with (checkout / path).open("ab") as output:
            output.write(b"\n# Synthetic v4 runtime scope fixture.\n")
    return commit(checkout, PATHS, "Synthetic runtime product")


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class FoundryMvpV4RuntimeScope(unittest.TestCase):
    def test_only_issuance_before_ordinary_merge(self):
        with candidate() as (checkout, head, checker):
            self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
            self.assertTrue(check_query(checkout, checker, "APBRA-160", ISSUER, PACKET | PATHS))
            self.assertTrue(check_query(checkout, checker, "APBRA-160", PRODUCT, PATHS))
            self.assertTrue(check_query(checkout, checker, "APBRA-160", PRODUCT + "-issuance", PACKET))
            hosted_checkout(checkout, BASE, head)
            with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
                self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
                with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                    self.assertTrue(check_query(checkout, checker, *checker["delivery_context"](checkout)))

    def test_product_only_after_ordinary_issuance_and_exact_scope(self):
        with candidate() as (checkout, head, checker):
            release = ordinary(checkout, BASE, head, 99993, ISSUER)
            self.assertEqual(ref(checkout, MAIN), release)
            self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
            git(checkout, "switch", "-c", PRODUCT, release)
            product = change_product(checkout)
            self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
            self.assertTrue(check_query(checkout, checker, "APBRA-160", PRODUCT, PATHS | {TASK}))
            self.assertTrue(check_query(checkout, checker, "APBRA-160", PRODUCT, PATHS - {min(PATHS)}))
            hosted_checkout(checkout, release, product)
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
                self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])
            ordinary(checkout, release, product, 99992, PRODUCT)
            self.assertEqual(check_query(checkout, checker, *checker["delivery_context"](checkout)), [])

    def test_exact_predecessor_and_export_without_authority(self):
        with candidate() as (checkout, _, checker), tempfile.TemporaryDirectory() as directory:
            wrapper = (checkout / WRAPPER).read_bytes()
            registered = checker["pn"]
            self.assertEqual(registered["runtime_preimage"](wrapper),
                             git(checkout, "show", BASE + ":" + WRAPPER))
            with self.assertRaises(ValueError):
                registered["runtime_preimage"](wrapper + b"\n# Altered runtime checker.\n")
            snapshot = Path(directory)
            for path in git(checkout, "ls-files").decode().splitlines():
                target = snapshot / path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(checkout / path, target)
            self.assertEqual(check_query(snapshot, checker, None, None, set()), [])
            self.assertTrue(check_query(snapshot, checker, "APBRA-160", ISSUER, PACKET))
            self.assertTrue(check_query(snapshot, checker, "APBRA-160", PRODUCT, PATHS))
            (snapshot / TASK).chmod(0o755)
            self.assertTrue(check_query(snapshot, checker, None, None, set()))
