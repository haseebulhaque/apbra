"""APBRA-160. Prove registration, history and exact documentation boundaries."""
import json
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
BASE = "b54a61d584dc8af884f793715ab7285359a89dcf"
ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-documentation-issuance-v2"
BRANCH = "agent/APBRA-DEVOPS/APBRA-160-report-documentation"
TASK = "tasks/APBRA-160-report-documentation-20261223.json"
HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
PACKET = {TASK, HELPER, WRAPPER, Path(__file__).relative_to(ROOT).as_posix()}
REMOVED = "docs/engineering/capstone-evidence.md"


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class ReportDocumentationSuccessor(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="apbra-guide-check-")
        self.addCleanup(directory.cleanup)
        root = self.root = Path(directory.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN, FROZEN + ":refs/fixtures/invitation")
        git(root, "branch", "main", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for path in PACKET:
            shutil.copyfile(ROOT / path, root / path)
        self.head = commit(root, PACKET, "Synthetic guide registration")
        self.checker = runpy.run_path(root / CHECKER)
        self.scope = self.checker["pn"]
        self.assertEqual(self.scope["GUIDE_PACKET"], PACKET)
        self.docs = set(json.loads((root / TASK).read_bytes())["allowed_paths"])
        self.assertEqual(self.docs, self.scope["GUIDE_PATHS"])
        self.assertEqual(len(self.docs), 23)
        self.assertEqual({k for k, v in self.scope["GUIDE_TEXT"].items() if v is None}, {REMOVED})
        self.assertTrue(all(p.endswith(".md") and not p.startswith(
            ("tests/bootstrap/fixtures/", "apps/web/knowledge/")) for p in self.docs))

    def state(self):
        return self.scope["guide_checkout"](self.root)[:2]

    def test_registration_and_release(self):
        self.assertEqual(self.state(), (ISSUER, []))
        self.assertEqual(check_query(self.root, self.checker, "APBRA-160", ISSUER, PACKET), [])
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", BRANCH, self.docs))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.assertEqual(self.state(), (ISSUER, []))
            for key, value in (("PR_HEAD_SHA", BASE), ("GITHUB_HEAD_REF", BRANCH), ("GITHUB_BASE_REF", "other")):
                with patch.dict(os.environ, {key: value}), self.assertRaises(ValueError):
                    self.state()
        issued = ordinary(self.root, BASE, self.head, 99501, ISSUER)
        self.assertEqual(self.state(), (None, [issued]))
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", ISSUER, PACKET))

    def test_receiver_inverse_requires_actual_unchanged_product(self):
        verify = self.scope["verify_isolated_copy_receiver_fixture"]
        receiver = self.root / self.scope["COPY_FIXTURE_RECEIVER"]
        verify(self.root, receiver)
        with self.assertRaises(ValueError):
            verify(self.root, ROOT / self.scope["COPY_FIXTURE_RECEIVER"])
        original = receiver.read_bytes()
        receiver.write_bytes(original + b"\n")
        with self.assertRaises(ValueError):
            verify(self.root, receiver)
        receiver.write_bytes(original)
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            verify(self.root, receiver)
        ordinary(self.root, BASE, self.head, 99506, ISSUER)
        verify(self.root, receiver)

    def test_historical_query_has_its_own_scope(self):
        scope = runpy.run_path(self.root / "scripts/check_agent_details_20261013.py")
        args = self.root, self.checker, "APBRA-160", scope["B"]
        self.assertEqual(check_query(*args, scope["P"]), [])
        self.assertTrue(check_query(*args, scope["P"] | {TASK}))
        (self.root / "README.md").write_text("Unrelated change\n")
        self.assertTrue(check_query(*args, scope["P"]))

    def test_registration_rejects_context_scope_and_dirty_files(self):
        for issue, branch, paths in (("APBRA-85", ISSUER, PACKET), ("APBRA-160", BRANCH, PACKET),
                                     ("APBRA-160", ISSUER, PACKET - {TASK}),
                                     ("APBRA-160", ISSUER, PACKET | {"README.md"})):
            with self.subTest(paths=paths):
                self.assertTrue(check_query(self.root, self.checker, issue, branch, paths))
        for name in PACKET | {"README.md"}:
            file = self.root / name
            data = file.read_bytes()
            file.write_bytes(data + b"\n")
            with self.assertRaises(ValueError):
                self.state()
            file.write_bytes(data)
        git(self.root, "switch", "-c", "agent/wrong")
        with self.assertRaises(ValueError):
            self.state()

    def test_rejects_premature_replay_and_changed_document_set(self):
        git(self.root, "switch", "-c", BRANCH)
        with self.assertRaises(ValueError):
            self.state()
        issued = ordinary(self.root, BASE, self.head, 99502, ISSUER)
        git(self.root, "switch", "-C", BRANCH, issued)
        (self.root / REMOVED).unlink()
        commit(self.root, {REMOVED}, "Incomplete documentation")
        with self.assertRaises(ValueError):
            self.state()
        git(self.root, "switch", "-C", BRANCH, issued)
        for name in self.docs:
            file = self.root / name
            if name == REMOVED:
                file.unlink()
            else:
                file.write_text("Unreviewed Markdown\n")
        head = commit(self.root, self.docs, "Substituted documentation")
        with self.assertRaises(ValueError):
            self.state()
        ordinary(self.root, issued, head, 99503, BRANCH)
        with self.assertRaises(ValueError):
            self.state()

    def test_changed_seal_mode_task_or_history(self):
        file = self.root / TASK
        original = file.read_bytes()
        file.write_text("{}\n")
        self.assertTrue(check_query(self.root, self.checker, "APBRA-160", ISSUER, PACKET))
        file.write_bytes(original)
        file.chmod(0o755)
        with self.assertRaises(ValueError):
            self.state()
        file.chmod(0o644)
        with (self.root / HELPER).open("ab") as out:
            out.write(b"\n")
        with self.assertRaises(ValueError):
            runpy.run_path(self.root / WRAPPER)
        shutil.copyfile(ROOT / HELPER, self.root / HELPER)
        git(self.root, "update-ref", MAIN, BASE + "^1")
        with self.assertRaises(ValueError):
            self.state()

    def test_static_copies_never_issue(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "copy"
            shutil.copytree(self.root, destination, ignore=shutil.ignore_patterns(".git"))
            for branch, paths in ((ISSUER, PACKET), (BRANCH, self.docs)):
                self.assertTrue(check_query(destination, self.checker, "APBRA-160", branch, paths))

    def test_successor_when_available(self):
        # The documentation text belongs only in its own later change.
        if (ROOT / REMOVED).exists():
            self.assertEqual(git(ROOT, "diff", "--name-only", BASE, "HEAD", "--", *sorted(self.docs)), b"")
            return
        issued = ordinary(self.root, BASE, self.head, 99504, ISSUER)
        git(self.root, "switch", "-c", BRANCH, issued)
        for name in self.docs - {REMOVED}:
            shutil.copyfile(ROOT / name, self.root / name)
        (self.root / REMOVED).unlink()
        child = commit(self.root, self.docs, "Reviewed documentation")
        self.assertEqual(self.state(), (BRANCH, [issued]))
        self.scope["verify_isolated_copy_receiver_fixture"](self.root, self.root / self.scope["COPY_FIXTURE_RECEIVER"])
        hosted_checkout(self.root, issued, child)
        with patch.dict(os.environ, GITHUB_HEAD_REF=BRANCH, GITHUB_BASE_REF="main", PR_HEAD_SHA=child):
            self.assertEqual(self.state(), (BRANCH, [issued]))
        released = ordinary(self.root, issued, child, 99505, BRANCH)
        self.assertEqual(self.state(), (None, [issued, released]))
        git(self.root, "switch", "-C", BRANCH, released)
        (self.root / "README.md").write_text("Unapproved replay\n")
        commit(self.root, {"README.md"}, "Replayed scope")
        with self.assertRaises(ValueError):
            self.state()
