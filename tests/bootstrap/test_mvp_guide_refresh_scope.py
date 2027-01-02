"""APBRA-160: the PR243 successor can register only the six reader guides."""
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
BASE = "cf4cb4a715322c0a4dd6cc075e91e1ec71aa2f34"
ISSUE = "APBRA-160"
ISSUER = "agent/APBRA-DEVOPS/APBRA-160-mvp-guide-registration"
BRANCH = "agent/APBRA-DEVOPS/APBRA-160-mvp-guide-refresh"
TASK = "tasks/APBRA-160-mvp-guide-refresh-20270102.json"
PACKET = {WRAPPER, "scripts/check_foundry_maintenance_authoring_scope.py", TASK,
          Path(__file__).relative_to(ROOT).as_posix()}
GUIDES = {"README.md", "apps/api/README.md", "apps/web/README.md",
          "MVP-ACCEPTANCE-CRITERIA.md", "docs/decisions/implementation-baseline.md",
          "docs/engineering/codex-handoff.md"}


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class GuideRefresh(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="apbra-guide-refresh-")
        self.addCleanup(folder.cleanup)
        root = self.root = Path(folder.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN, FROZEN + ":refs/fixtures/invitation")
        git(root, "branch", "main", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for name in PACKET:
            shutil.copyfile(ROOT / name, root / name)
        self.head = commit(root, PACKET, "Synthetic guide registration")
        self.checker = runpy.run_path(root / CHECKER)
        self.rules = self.checker["pn"]

    def state(self):
        return self.rules["guide_checkout"](self.root)[:2]

    def denied(self):
        with self.assertRaises((ValueError, subprocess.CalledProcessError)):
            self.state()

    def test_exact_issuer_direct_hosted_ordinary_and_no_replay(self):
        self.assertEqual(json.loads((self.root / TASK).read_text())["allowed_paths"], sorted(GUIDES))
        self.assertEqual(self.rules["REFRESH_PACKET"], PACKET)
        self.assertEqual(set(self.rules["REFRESH_TEXT"]), GUIDES)
        self.assertEqual(self.state()[0], ISSUER)
        self.assertFalse(check_query(self.root, self.checker, ISSUE, ISSUER, PACKET))
        for issue, branch, paths in [
            ("APBRA-85", ISSUER, PACKET), (ISSUE, ISSUER, PACKET | GUIDES),
            (ISSUE, ISSUER, PACKET - {TASK}), (ISSUE, BRANCH, GUIDES),
            (ISSUE, self.rules["FIELD_BRANCH"], self.rules["UPLOAD_FILES"]),
        ]:
            self.assertTrue(check_query(self.root, self.checker, issue, branch, paths))
        hosted_checkout(self.root, BASE, self.head)
        with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=self.head):
            self.assertEqual(self.state()[0], ISSUER)
            for key, wrong in (("PR_HEAD_SHA", BASE), ("GITHUB_HEAD_REF", BRANCH), ("GITHUB_BASE_REF", "other")):
                with patch.dict(os.environ, {key: wrong}):
                    self.denied()
        issued = ordinary(self.root, BASE, self.head, 99891, ISSUER)
        self.assertEqual(self.state()[1][-1], issued)
        self.assertTrue(check_query(self.root, self.checker, ISSUE, ISSUER, PACKET))
        git(self.root, "switch", "-c", BRANCH, issued)
        self.denied()
        for name in GUIDES:
            path = self.root / name
            path.write_bytes(path.read_bytes() + b"\n")
        child = commit(self.root, GUIDES, "Right paths but unregistered bytes")
        self.denied()
        hosted_checkout(self.root, issued, child)
        with patch.dict(os.environ, GITHUB_HEAD_REF=BRANCH, GITHUB_BASE_REF="main", PR_HEAD_SHA=child):
            self.denied()
        ordinary(self.root, issued, child, 99892, BRANCH)
        self.denied()

    def test_successor_inventory_and_historical_boundary(self):
        # On the registration the old guides must still pass unchanged.
        # On the successor, use the actual six files for both checkout shapes.
        files = self.rules["REFRESH_TEXT"]
        original = {p: self.rules["GUIDE_REVISED"][p] for p in GUIDES}
        self.assertTrue(self.rules["author_exact_files"](self.root, original))
        if self.rules["author_exact_files"](ROOT, original):
            self.assertFalse(self.rules["author_exact_files"](ROOT, files))
            return
        self.assertTrue(self.rules["author_exact_files"](ROOT, files))
        issued = ordinary(self.root, BASE, self.head, 99894, ISSUER)
        git(self.root, "switch", "-c", BRANCH, issued)
        for name in GUIDES:
            shutil.copyfile(ROOT / name, self.root / name)
        child = commit(self.root, GUIDES, "Exact approved six-guide successor")
        self.assertEqual(self.state()[0], BRANCH)
        self.assertFalse(check_query(self.root, self.checker, ISSUE, BRANCH, GUIDES))
        with self.assertRaises(ValueError):
            self.rules["guide_inventory"](self.root)
        hosted_checkout(self.root, issued, child)
        with patch.dict(os.environ, GITHUB_HEAD_REF=BRANCH, GITHUB_BASE_REF="main", PR_HEAD_SHA=child):
            self.assertEqual(self.state()[0], BRANCH)
        merged = ordinary(self.root, issued, child, 99895, BRANCH)
        self.assertEqual(self.state()[1][-1], merged)
        self.assertTrue(check_query(self.root, self.checker, ISSUE, BRANCH, GUIDES))

    def test_task_substitution_hidden_mode_mixed_and_wrong_parent(self):
        for name in (TASK, "apps/web/README.md", "apps/api/src/apbra_api/tenant_report_session.py"):
            path = self.root / name
            data = path.read_bytes()
            git(self.root, "update-index", "--assume-unchanged", name)
            path.write_bytes(data + b"\n")
            self.denied()
            path.write_bytes(data)
            path.chmod(0o755)
            self.denied()
            path.chmod(0o644)
            git(self.root, "update-index", "--no-assume-unchanged", name)
        self.assertEqual(self.state()[0], ISSUER)
        path = self.root / TASK
        path.write_bytes(path.read_bytes() + b"\n")
        git(self.root, "add", TASK)
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()
        shutil.copyfile(ROOT / TASK, path)
        commit(self.root, {TASK}, "Same files but additional parent")
        self.denied()
        ordinary(self.root, BASE, self.head, 99893, BRANCH)
        self.denied()

    def test_no_authority_from_static_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            snapshot = Path(folder)
            shutil.copytree(self.root, snapshot, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            for branch, paths in ((ISSUER, PACKET), (BRANCH, GUIDES)):
                self.assertTrue(check_query(snapshot, self.checker, ISSUE, branch, paths))
