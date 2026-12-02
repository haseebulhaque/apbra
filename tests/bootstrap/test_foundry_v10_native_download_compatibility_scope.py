"""Exercise the five native receiver paths only after their ordinary registration release."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import runpy
import stat
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_report_documentation_scope import check_query, commit, hosted_checkout, ordinary
from test_native_invitation_release_readback import (
    CHECKER, FROZEN, INVITE, MAIN, WRAPPER, ancestry_commit,
    candidate as invitation_candidate, git, point_main, ref,
)
from test_workspace_pagination_chevron_scope import PRODUCT as HOME, style_candidate


ROOT = Path(__file__).resolve().parents[2]
BASE = "2dcf6eaa2bf71cbc83b3fe14239df7c84a1e8e15"
PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-v10-native-download-compatibility"
ISSUER = PRODUCT + "-issuance"
TASK = "tasks/APBRA-160-foundry-v10-native-download-compatibility-20261202.json"
PACKET = {WRAPPER, TASK, "tests/bootstrap/test_foundry_v10_native_download_compatibility_scope.py"}
RECEIVER = {"apps/api/src/apbra_api/foundry_v10_report_transport.py",
            "apps/api/tests/test_foundry_v10_report_transport.py",
            "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
            "apps/api/src/apbra_api/request_outputs.py",
            "apps/api/tests/test_native_response_integration.py"}


@contextmanager
def registration():
    with tempfile.TemporaryDirectory(prefix="apbra-native-download-") as directory:
        root = Path(directory) / "checkout"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN, FROZEN + ":refs/fixtures/invitation")
        git(root, "reset", "--hard", BASE)
        git(root, "switch", "-c", ISSUER)
        releases = git(ROOT, "log", "--first-parent", "--diff-filter=A", "--format=%H",
                       MAIN, "--", TASK).decode().splitlines()
        for name in PACKET:
            data = git(ROOT, "show", releases[-1] + ":" + name) if releases else (ROOT / name).read_bytes()
            (root / name).write_bytes(data)
        head = commit(root, PACKET, "Synthetic native download registration")
        yield root, head, runpy.run_path(root / CHECKER)


def propose(root, base, paths):
    git(root, "switch", "-C", PRODUCT, base)
    for path in paths:
        with (root / path).open("ab") as output:
            output.write(b"\n# Synthetic finite-path fixture.\n")
    return commit(root, paths, "Synthetic receiver implementation")


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class NativeDownloadScope(unittest.TestCase):
    def assert_valid(self, root, checker):
        self.assertEqual(check_query(root, checker, *checker["delivery_context"](root)), [])

    def assert_denied(self, root, checker):
        errors = check_query(root, checker, *checker["delivery_context"](root))
        self.assertTrue(errors)
        self.assertFalse(any(e.startswith("Checker failure:") for e in errors), errors)

    def test_only_exact_registration_in_direct_and_hosted_context(self):
        with registration() as (root, head, checker):
            self.assert_valid(root, checker)
            for path in (RECEIVER, PACKET | RECEIVER):
                self.assertTrue(check_query(root, checker, "APBRA-160", ISSUER, path))
            hosted_checkout(root, BASE, head)
            with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
                self.assert_valid(root, checker)
                with patch.dict(os.environ, PR_HEAD_SHA=FROZEN):
                    self.assert_denied(root, checker)

    def test_ordinary_registration_precedes_only_exact_five_path_product(self):
        with registration() as (root, head, checker):
            release = ordinary(root, BASE, head, 99991, ISSUER)
            self.assert_valid(root, checker)
            product = propose(root, release, RECEIVER)
            self.assert_valid(root, checker)
            hosted_checkout(root, release, product)
            with patch.dict(os.environ, GITHUB_HEAD_REF=PRODUCT, GITHUB_BASE_REF="main", PR_HEAD_SHA=product):
                self.assert_valid(root, checker)
            final = ordinary(root, release, product, 99992, PRODUCT)
            self.assertEqual(ref(root, MAIN), final)
            self.assert_valid(root, checker)

    def test_reject_unreleased_or_modified_registration_and_mixed_paths(self):
        with registration() as (root, head, checker):
            propose(root, head, RECEIVER)
            self.assert_denied(root, checker)
            point_main(root, BASE)
            release = ordinary(root, BASE, head, 99991, ISSUER)
            transport_only = {path for path in RECEIVER if "report_transport" in path}
            for paths in (transport_only, RECEIVER - {"apps/api/src/apbra_api/request_outputs.py"},
                          RECEIVER | {"apps/web/src/style.css"}):
                propose(root, release, paths)
                self.assert_denied(root, checker)
            point_main(root, release)
            git(root, "switch", "-C", PRODUCT)
            target = root / TASK
            target.write_bytes(target.read_bytes() + b"\n")
            commit(root, {TASK}, "Synthetic governance mutation")
            self.assert_denied(root, checker)

    def test_reconstructed_predecessor_and_physical_file_identity(self):
        with registration() as (root, head, checker):
            runtime = checker["pn"]
            original = git(root, "show", BASE + ":" + WRAPPER)
            self.assertEqual(runtime["download_prefix"](root), original)
            earlier = runpy.run_path(ROOT / WRAPPER)
            self.assertEqual(hashlib.sha256(original).hexdigest(), earlier["DOWNLOAD_PREVIOUS_CHECKER"])
            wrapper = root / WRAPPER
            original_wrapper = wrapper.read_bytes()
            markers = (b"# End historical public-v2 inverse.\n", runtime["DOWNLOAD_MARKER"])
            for marker in markers:
                wrapper.write_bytes(original_wrapper + marker)
                with self.assertRaises(ValueError):
                    runtime["download_prefix"](root)
                wrapper.write_bytes(original_wrapper)
            target = root / sorted(RECEIVER)[0]
            mode = stat.S_IMODE(target.stat().st_mode)
            target.chmod(mode | stat.S_IXUSR)
            with self.assertRaises(ValueError):
                runtime["download_state"](root)
            target.chmod(mode)
            saved = target.read_bytes()
            target.unlink()
            target.symlink_to(root / sorted(RECEIVER)[1])
            with self.assertRaises(ValueError):
                runtime["download_state"](root)
            target.unlink()
            target.write_bytes(saved)
            target.chmod(mode)
            self.assertEqual(ref(root), head)
            self.assertEqual(runtime["download_state"](root)[4], ISSUER)

    def test_wrong_ordinary_merge_and_later_protected_drift(self):
        with registration() as (root, head, checker):
            release = ordinary(root, BASE, head, 99991, ISSUER)
            bad = ancestry_commit(root, ref(root, release + "^{tree}"), [BASE, head],
                                  "Merge pull request #99991 from haseebulhaque/" + PRODUCT)
            point_main(root, bad)
            self.assert_denied(root, checker)
            point_main(root, release)
            product = propose(root, release, RECEIVER)
            published = ordinary(root, release, product, 99992, PRODUCT)
            git(root, "switch", "-C", PRODUCT, published)
            target = root / sorted(RECEIVER)[0]
            target.write_bytes(target.read_bytes() + b"\n")
            extra = commit(root, {sorted(RECEIVER)[0]}, "Synthetic later transport edit")
            ordinary(root, published, extra, 99993, PRODUCT)
            self.assert_denied(root, checker)

    def test_existing_home_and_frozen_invitation_stay_authorized(self):
        with registration() as (root, head, checker):
            registered = ordinary(root, BASE, head, 99991, ISSUER)
            current = ordinary(root, registered, propose(root, registered, RECEIVER), 99992, PRODUCT)
            home = style_candidate(root, current)
            self.assert_valid(root, checker)
            current = ordinary(root, current, home, 99993, HOME)
            self.assert_valid(root, checker)
            invitation = invitation_candidate(root, current)
            self.assert_valid(root, checker)
            ordinary(root, current, invitation, 185, INVITE)
            self.assert_valid(root, checker)

    def test_old_static_fixture_cannot_issue_and_missing_released_packet_is_denied(self):
        with registration() as (root, head, checker):
            runtime = checker["pn"]
            with tempfile.TemporaryDirectory() as directory:
                static = Path(directory)
                self.assertTrue(runtime["download_before_release"](static))
                args = (static, {}, lambda *args: [], lambda *args: [], "APBRA-160", PRODUCT, RECEIVER)
                self.assertTrue(runtime["stage_authorities"](*args)[1])
            release = ordinary(root, BASE, head, 99991, ISSUER)
            git(root, "switch", "-C", PRODUCT, release)
            git(root, "rm", "--", *(sorted(PACKET - {WRAPPER})))
            git(root, "commit", "-m", "Synthetic removal of both registration records")
            self.assertFalse(runtime["download_before_release"](root))
            with self.assertRaises(ValueError):
                runtime["download_state"](root)
