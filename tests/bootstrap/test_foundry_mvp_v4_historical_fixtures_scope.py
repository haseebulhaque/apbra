"""Keep the exact runtime transition separate from historical fixture readback."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_mvp_v4_runtime_scope import PATHS, PRODUCT, change_product
from test_foundry_report_documentation_scope import check_query, commit, hosted_checkout, ordinary
from test_native_invitation_release_readback import CHECKER, FROZEN, MAIN, WRAPPER, git


ROOT = Path(__file__).resolve().parents[2]
BASE = "78e6cee25c206e198893c9253cab35b646de1be0"
BRANCH = PRODUCT.replace("-runtime", "-historical-fixtures")
TASK = "tasks/APBRA-160-foundry-mvp-v4-historical-fixtures-20261205.json"
PACKET = {WRAPPER, TASK, Path(__file__).relative_to(ROOT).as_posix()}
HANDOFF_TEST = "apps/api/tests/test_foundry_memory_handoff.py"


@contextmanager
def fixture():
    with tempfile.TemporaryDirectory(prefix="apbra-v4-historical-fixture-") as folder:
        root = Path(folder)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(root, "reset", "--hard", BASE)
        git(root, "switch", "-c", BRANCH, BASE)
        for path in PACKET:
            shutil.copyfile(ROOT / path, root / path)
        head = commit(root, PACKET, "Synthetic historical fixture correction")
        yield root, head, runpy.run_path(root / CHECKER)


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class V4HistoricalFixtureScope(unittest.TestCase):
    def test_ordinary_correction_preserves_historical_inputs(self):
        with fixture() as (root, head, checker):
            wrapper = checker["pn"]
            original = git(root, "show", BASE + ":" + WRAPPER)
            current = (root / WRAPPER).read_bytes()
            self.assertEqual(wrapper["fixture_preimage"](current), original)
            with self.assertRaises(ValueError):
                wrapper["fixture_preimage"](current + b"\n# changed")
            self.assertEqual(check_query(root, checker, *checker["delivery_context"](root)), [])
            self.assertTrue(check_query(root, checker, "APBRA-160", BRANCH, PACKET | PATHS))
            hosted_checkout(root, BASE, head)
            with patch.dict(os.environ, GITHUB_HEAD_REF=BRANCH, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
                self.assertEqual(check_query(root, checker, *checker["delivery_context"](root)), [])
                with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                    self.assertTrue(check_query(root, checker, *checker["delivery_context"](root)))
            ordinary(root, BASE, head, 99196, BRANCH)
            self.assertEqual(check_query(root, checker, *checker["delivery_context"](root)), [])

    def test_exact_product_scope_and_witness_across_checkout_shapes(self):
        with fixture() as (root, head, checker):
            corrected = ordinary(root, BASE, head, 99196, BRANCH)
            git(root, "switch", "-c", PRODUCT, corrected)
            product = change_product(root)
            wrapper = checker["pn"]
            nv = checker["nv"]

            def check_product():
                context = checker["delivery_context"](root)
                self.assertEqual(context, ("APBRA-160", PRODUCT, PATHS))
                self.assertEqual(check_query(root, checker, *context), [])
                self.assertTrue(check_query(root, checker, "APBRA-160", PRODUCT, PATHS | {TASK}))
                witness = wrapper["qualified_paths"](root, checker, *context, nv["OVERLAP"], nv["CANDIDATE"])
                self.assertIn("apps/api/src/apbra_api/model_provider.py", witness)
                self.assertFalse(witness & PACKET)
                self.assertFalse(wrapper["qualified_paths"](
                    root, checker, "APBRA-160", PRODUCT, PATHS - {HANDOFF_TEST},
                    nv["OVERLAP"], nv["CANDIDATE"]))
                altered = dict(nv["OVERLAP"])
                altered[next(iter(altered))] = "0" * 64
                self.assertFalse(wrapper["qualified_paths"](
                    root, checker, *context, altered, nv["CANDIDATE"]))

            check_product()
            owner_metadata = root / "apps/api/src/apbra_api/foundry_owner_metadata.py"
            owner_metadata.chmod(0o755)
            self.assertFalse(nv["qualified_for_checker"](root, checker))
            owner_metadata.chmod(0o644)
            hosted_checkout(root, corrected, product)
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main",
                            PR_HEAD_SHA=product):
                check_product()
            ordinary(root, corrected, product, 99197, PRODUCT)
            self.assertEqual(check_query(root, checker, *checker["delivery_context"](root)), [])

    def test_gitless_copy_cannot_gain_runtime_or_rewrite_history(self):
        with fixture() as (root, _, checker), tempfile.TemporaryDirectory() as folder:
            export = Path(folder)
            for name in git(root, "ls-files").decode().splitlines():
                target = export / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(root / name, target)
            wrapper = checker["pn"]
            test = export / HANDOFF_TEST
            original = test.read_bytes()
            self.assertEqual(hashlib.sha256(original).hexdigest(), wrapper["COPY_FIXTURE_TEST_SHA"])
            self.assertEqual(check_query(export, checker, None, None, set()), [])
            self.assertTrue(check_query(export, checker, "APBRA-160", PRODUCT, PATHS))
            self.assertTrue(check_query(export, checker, "APBRA-160", BRANCH, PACKET))
            test.write_bytes(original +
                             b"\n\ndef test_mvp_v4_rejects_wrong_signed_in_settings_deployment_before_bearer("
                             b"garbage):\n    pass\n")
            self.assertEqual(wrapper["parallel_test_bytes"](export, HANDOFF_TEST), test.read_bytes())
            self.assertTrue(check_query(export, checker, None, None, set()))


if __name__ == "__main__":
    unittest.main()
