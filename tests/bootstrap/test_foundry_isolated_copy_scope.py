"""Exercise the isolated-copy scope on actual PR205 history and synthetic successors."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_report_documentation_scope import (
    CHECKER, FROZEN, MAIN, WRAPPER, ancestry_commit, check_query, commit, git,
    hosted_checkout, ordinary, point_main, ref,
)

from test_workspace_pagination_chevron_scope import PRODUCT as HOME_PRODUCT, STYLE, style_candidate


ROOT = Path(__file__).resolve().parents[2]
BASE = "cf867152b3b9fef3ccf865c5570cf67f7a5bca95"
SOURCE_TREE = "a5768c8e712fbef4e79a4e5ccc2c1a3532bb3f7f"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-isolated-copy"
ISSUER = PRODUCT + "-issuance"
TASK = "tasks/APBRA-160-foundry-isolated-copy-20261130.json"
PACKET = {WRAPPER, TASK, "tests/bootstrap/test_foundry_isolated_copy_scope.py"}
SCOPE = {
    "apps/api/src/apbra_api/foundry_memory_handoff.py",
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/src/apbra_api/foundry_v10_report_transport.py",
    "apps/api/src/apbra_api/native_response_api.py",
    "apps/api/tests/test_foundry_v10_demo_receiver.py",
    "apps/api/tests/test_foundry_v10_report_transport.py",
    "apps/api/tests/test_native_response_integration.py",
}


@contextmanager
def issuance_fixture():
    with tempfile.TemporaryDirectory(prefix="apbra-isolated-copy-") as directory:
        root = Path(directory) / "checkout"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/frozen-invitation")
        git(root, "reset", "--hard", BASE)
        git(root, "switch", "-c", ISSUER)
        released = git(ROOT, "log", "--first-parent", "--diff-filter=A", "--format=%H",
                       MAIN, "--", TASK).decode().splitlines()
        for path in PACKET:
            data = git(ROOT, "show", released[-1] + ":" + path) if released else (ROOT / path).read_bytes()
            (root / path).write_bytes(data)
        head = commit(root, PACKET, "Synthetic isolated-copy issuance")
        yield root, head, runpy.run_path(root / CHECKER)


def product_candidate(root, base, paths=SCOPE):
    git(root, "switch", "-C", PRODUCT, base)
    for path in paths:
        with (root / path).open("ab") as file:
            file.write(b"\n# Inert fixture for the approved successor file set.\n")
    return commit(root, paths, "Synthetic isolated-copy product proposal")


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class FoundryIsolatedCopyScope(unittest.TestCase):
    def assert_allowed(self, root, checker, branch, paths):
        context = ("APBRA-160" if branch not in (None, "main") else None, branch, set(paths))
        self.assertEqual(checker["delivery_context"](root), context)
        self.assertEqual(check_query(root, checker, *context), [])

    def assert_denied(self, root, checker, branch, paths):
        faults = check_query(root, checker, "APBRA-160" if branch not in (None, "main") else None, branch, set(paths))
        self.assertTrue(faults, (branch, paths))
        self.assertFalse(any(x.startswith("Checker failure:") for x in faults), faults)

    def assert_hosted(self, root, checker, base, head, branch, paths):
        hosted_checkout(root, base, head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=branch, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
            self.assert_allowed(root, checker, branch, paths)
            with patch.dict(os.environ, PR_HEAD_SHA=base):
                self.assert_denied(root, checker, branch, paths)

    def test_issuance_authenticates_base_and_exact_candidate(self):
        with issuance_fixture() as (root, head, checker):
            self.assertEqual(ref(root, BASE + "^{tree}"), SOURCE_TREE)
            task = json.loads((root / TASK).read_bytes())
            self.assertEqual(task["branch"], PRODUCT)
            self.assertEqual(task["base_commit"], BASE)
            self.assertEqual(set(task["allowed_paths"]), SCOPE)
            self.assert_allowed(root, checker, ISSUER, PACKET)
            self.assert_denied(root, checker, ISSUER, PACKET - {TASK})
            self.assert_denied(root, checker, ISSUER, PACKET | SCOPE)
            self.assert_hosted(root, checker, BASE, head, ISSUER, PACKET)
            git(root, "switch", ISSUER)
            with (root / TASK).open("ab") as file:
                file.write(b"\n")
            self.assert_denied(root, checker, ISSUER, PACKET)

    def test_only_ordinary_issuance_enables_the_exact_product(self):
        with issuance_fixture() as (root, head, checker):
            product_candidate(root, BASE)
            self.assert_denied(root, checker, PRODUCT, SCOPE)
            fake = ancestry_commit(root, ref(root, head + "^{tree}"), [BASE], "Synthetic nonordinary issuance")
            point_main(root, fake)
            self.assert_denied(root, checker, "main", set())
            issued = ordinary(root, BASE, head, 9952, ISSUER)
            self.assert_allowed(root, checker, "main", set())
            partial = SCOPE - {"apps/api/tests/test_native_response_integration.py"}
            product_candidate(root, issued, partial)
            self.assert_denied(root, checker, PRODUCT, partial)
            product = product_candidate(root, issued)
            self.assert_allowed(root, checker, PRODUCT, SCOPE)
            self.assert_hosted(root, checker, issued, product, PRODUCT, SCOPE)
            ordinary(root, issued, product, 9953, PRODUCT)
            self.assert_allowed(root, checker, "main", set())

    def test_home_and_copy_releases_keep_each_first_parent_view(self):
        for home_first in (True, False):
            with self.subTest(home_first=home_first), issuance_fixture() as (root, head, checker):
                main = ordinary(root, BASE, head, 9952, ISSUER)
                ordered = ((HOME_PRODUCT, {STYLE}, style_candidate), (PRODUCT, SCOPE, product_candidate))
                if not home_first:
                    ordered = ordered[::-1]
                for number, (branch, paths, prepare) in enumerate(ordered, start=9953):
                    child = prepare(root, main)
                    self.assert_allowed(root, checker, branch, paths)
                    main = ordinary(root, main, child, number, branch)
                    self.assert_allowed(root, checker, "main", set())
