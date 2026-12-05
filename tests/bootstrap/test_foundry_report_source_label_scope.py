"""The label registration cannot issue a different change or rewrite past fixtures."""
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
BASE = "c580e9c99950115c4932de4e27b1c171dc90f3f1"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-report-source-label"
ISSUER = PRODUCT + "-issuance"
TASK = "tasks/APBRA-160-foundry-report-source-label-20261205.json"
HELPER = "scripts/check_foundry_report_source_label.py"
PACKET = {WRAPPER, TASK, HELPER, Path(__file__).relative_to(ROOT).as_posix()}
PRODUCT_FILES = {
    "apps/web/src/BusinessReportJourney.tsx",
    "apps/web/src/BusinessReportJourney.test.tsx",
    "apps/web/e2e/native-outputs.spec.ts",
}
WORDING = b"Verified service records identify Microsoft Foundry and its file tool as the source of this package."


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class FoundryReportSourceLabelScope(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-report-label-")
        self.addCleanup(folder.cleanup)
        self.root = root = Path(folder.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/invitation")
        git(root, "reset", "--hard", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for path in PACKET:
            shutil.copyfile(ROOT / path, root / path)
        self.issuer = commit(root, PACKET, "Synthetic label registration")
        self.checker = runpy.run_path(root / CHECKER)

    def check_active(self):
        root, checker = self.root, self.checker
        self.assertEqual(check_query(root, checker, *checker["delivery_context"](root)), [])

    def test_issuer_is_exact_and_preserves_predecessor(self):
        root, checker = self.root, self.checker
        policy = checker["pn"]
        wrapper = (root / WRAPPER).read_bytes()
        self.assertEqual(policy["label_preimage"](wrapper), git(root, "show", BASE + ":" + WRAPPER))
        self.assertLessEqual(len(wrapper), 262144)
        with self.assertRaises(ValueError):
            policy["label_preimage"](wrapper + b"# drift\n")
        (root / WRAPPER).write_bytes(b"# Prefix drift\n" + wrapper)
        try:
            with self.assertRaisesRegex(ValueError, "protected predecessor"):
                policy["label_task"](root)
        finally:
            (root / WRAPPER).write_bytes(wrapper)
        self.check_active()
        self.assertTrue(check_query(root, checker, "APBRA-160", ISSUER, PACKET | PRODUCT_FILES))
        hosted_checkout(root, BASE, self.issuer)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.issuer):
            self.check_active()
            with patch.dict(os.environ, PR_HEAD_SHA=BASE):
                self.assertTrue(check_query(root, checker, *checker["delivery_context"](root)))
        ordinary(root, BASE, self.issuer, 99195, ISSUER)
        self.check_active()

    def test_exact_product_and_protected_download_assertions(self):
        root, checker = self.root, self.checker
        base = ordinary(root, BASE, self.issuer, 99195, ISSUER)
        git(root, "switch", "-c", PRODUCT, base)
        replacements = {
            "apps/web/src/BusinessReportJourney.tsx": [
                (b"Verified service records identify Foundry v10 and its file tool as the source of this package.", WORDING),
            ],
            "apps/web/src/BusinessReportJourney.test.tsx": [
                (b"toMatch(/Verified service records identify Foundry v10/);", b"toBe('" + WORDING + b"');"),
            ],
            "apps/web/e2e/native-outputs.spec.ts": [
                (b"getByText(/Verified service records identify Foundry/)", b"getByText(/Verified service records identify/)"),
                (b"getByText(/Verified service records identify Foundry v10/)",
                 b"getByText('" + WORDING + b"',{exact:true})"),
            ],
        }
        for name, pairs in replacements.items():
            path = root / name
            content = path.read_bytes()
            for before, after in pairs:
                self.assertEqual(content.count(before), 1)
                content = content.replace(before, after, 1)
            path.write_bytes(content)
            self.assertEqual(hashlib.sha256(content).hexdigest(), checker["pn"]["LABEL_WEB"][name])
        product = commit(root, PRODUCT_FILES, "Synthetic exact label product")
        self.check_active()
        self.assertTrue(check_query(root, checker, "APBRA-160", PRODUCT, PRODUCT_FILES | {HELPER}))
        hosted_checkout(root, base, product)
        with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
            self.check_active()
        ordinary(root, base, product, 99194, PRODUCT)
        self.check_active()

    def test_missing_mutated_or_executable_helper_cannot_authorize(self):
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


if __name__ == "__main__":
    unittest.main()
