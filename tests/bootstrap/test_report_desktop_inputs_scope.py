"""APBRA-160 registration and single-use product scope after the PR245 guides."""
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
BASE = "a924a42ec051b505a776907ff7873f2dbb463e56"
ISSUE = "APBRA-160"
ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-desktop-inputs-registration"
BRANCH = "agent/APBRA-DEVOPS/APBRA-160-report-desktop-inputs"
TASK = "tasks/APBRA-160-report-desktop-inputs-20270102.json"
PACKET = {WRAPPER, "scripts/check_foundry_maintenance_authoring_scope.py", TASK,
          Path(__file__).relative_to(ROOT).as_posix()}
FILES = {
    "apps/api/alembic/versions/20270102_19_report_reference_documents.py",
    "apps/api/src/apbra_api/api.py",
    "apps/api/src/apbra_api/evidence.py",
    "apps/api/src/apbra_api/native_case_files.py",
    "apps/api/src/apbra_api/persistence.py",
    "apps/api/src/apbra_api/reference_material.py",
    "apps/api/src/apbra_api/tenant_report_session.py",
    "apps/api/src/apbra_api/tenant_settings.py",
    "apps/api/tests/test_config.py",
    "apps/api/tests/test_evidence.py",
    "apps/api/tests/test_migrations.py",
    "apps/api/tests/test_native_case_files.py",
    "apps/api/tests/test_native_organisation.py",
    "apps/api/tests/test_reference_material.py",
    "apps/api/tests/test_tenant_report_session.py",
    "apps/api/tests/test_tenant_settings.py",
    "apps/web/e2e/private-case.spec.ts",
    "apps/web/src/BusinessReportJourney.test.tsx",
    "apps/web/src/BusinessReportJourney.tsx",
    "apps/web/src/api.ts",
    "apps/web/src/durableConversation.test.tsx",
    "apps/web/src/durableConversation.tsx",
}
MIGRATION = "apps/api/alembic/versions/20270102_19_report_reference_documents.py"


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class DesktopInputs(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="apbra-report-inputs-")
        self.addCleanup(directory.cleanup)
        root = self.root = Path(directory.name)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN, FROZEN + ":refs/fixtures/invitation")
        git(root, "branch", "main", BASE)
        git(root, "switch", "-c", ISSUER, BASE)
        for name in PACKET:
            shutil.copyfile(ROOT / name, root / name)
        self.head = commit(root, PACKET, "Synthetic desktop input registration")
        self.checker = runpy.run_path(root / CHECKER)
        self.rules = self.checker["pn"]

    def state(self):
        return self.rules["guide_checkout"](self.root)[:2]

    def denied(self):
        with self.assertRaises((ValueError, subprocess.CalledProcessError)):
            self.state()

    def hosted(self, parent, child, branch):
        hosted_checkout(self.root, parent, child)
        with patch.dict(os.environ, GITHUB_HEAD_REF=branch, GITHUB_BASE_REF="main", PR_HEAD_SHA=child):
            self.assertEqual(self.state()[0], branch)
            for key, value in (("GITHUB_HEAD_REF", "other"), ("PR_HEAD_SHA", parent),
                               ("GITHUB_BASE_REF", "release")):
                with patch.dict(os.environ, {key: value}):
                    self.denied()

    def issue(self):
        issued = ordinary(self.root, BASE, self.head, 99901, ISSUER)
        git(self.root, "switch", "-c", BRANCH, issued)
        self.denied()
        # Only disposable Git fixtures change here. Never import or run product code.
        for name in FILES:
            with (self.root / name).open("ab") as stream:
                stream.write(b"\n")
                if name == MIGRATION:
                    stream.write(b"# Synthetic path inventory\n")
        return issued

    def test_registration_then_exact_child_and_no_replay(self):
        self.assertEqual(self.rules["DESKTOP_PACKET"], PACKET)
        self.assertEqual(self.rules["DESKTOP_FILES"], FILES)
        self.assertEqual(json.loads((self.root / TASK).read_bytes())["allowed_paths"], sorted(FILES))
        self.assertEqual(self.state()[0], ISSUER)
        args = self.root, self.checker
        self.assertEqual(check_query(*args, ISSUE, ISSUER, PACKET), [])
        for task, branch, paths in (("APBRA-85", ISSUER, PACKET), (ISSUE, BRANCH, FILES),
                                    (ISSUE, ISSUER, PACKET | FILES), (ISSUE, ISSUER, PACKET - {TASK})):
            self.assertTrue(check_query(*args, task, branch, paths))
        self.hosted(BASE, self.head, ISSUER)
        issued = self.issue()
        child = commit(self.root, FILES, "Synthetic product path witness")
        self.assertEqual(self.state()[0], BRANCH)
        self.assertEqual(check_query(*args, ISSUE, BRANCH, FILES), [])
        for branch, paths in ((ISSUER, PACKET), (BRANCH, FILES - {MIGRATION}),
                              (BRANCH, FILES | {"README.md"}), (self.rules["FIELD_BRANCH"], self.rules["UPLOAD_FILES"])):
            self.assertTrue(check_query(*args, ISSUE, branch, paths))
        # Only the tenant boundary moves. The bootstrap release stays pinned.
        nv = runpy.run_path(self.root / "scripts/check_nv.py")
        settings = "apps/api/src/apbra_api/tenant_settings.py"
        config = "apps/api/src/apbra_api/config.py"
        self.assertNotIn(config, FILES)
        self.assertTrue(check_query(*args, ISSUE, BRANCH, FILES | {config}))
        supplied = self.checker["delivery_context"](self.root)
        self.assertEqual(supplied, (ISSUE, BRANCH, FILES))
        witness = self.rules["qualified_paths"]
        pins = nv["OVERLAP"], nv["CANDIDATE"]
        qualified = witness(*args, *supplied, *pins)
        self.assertIn(settings, qualified)
        self.assertNotIn(config, qualified)
        self.assertFalse(witness(*args, ISSUE, ISSUER, PACKET, *pins))
        self.assertFalse(witness(*args, *supplied, pins[0], "0" * 40))
        self.hosted(issued, child, BRANCH)
        merged = ordinary(self.root, issued, child, 99902, BRANCH)
        self.assertEqual(self.state()[1][-2:], [issued, merged])
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            shutil.copytree(self.root, copy, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            self.rules["desktop_snapshot"](copy, self.root)
            # Previously issued queries still exercise only their own scope.
            with patch.object(Path, "cwd", return_value=self.root):
                old = json.loads((copy / "tasks/APBRA-144-ai-native-iterative-clarification.json").read_bytes())
                self.assertEqual(check_query(copy, self.checker, "APBRA-144", old["branch"],
                                             {"apps/web/src/clarification.ts"}), [])
                for task, branch, paths in ((ISSUE, BRANCH, FILES), (ISSUE, ISSUER, PACKET),
                                            ("APBRA-144", old["branch"], {MIGRATION}),
                                            ("report-input-inventory", "", {MIGRATION})):
                    self.assertTrue(check_query(copy, self.checker, task, branch, paths))
            for name in (MIGRATION, TASK, "apps/api/src/apbra_api/evidence.py"):
                path = copy / name
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                with self.assertRaises(ValueError):
                    self.rules["desktop_snapshot"](copy, self.root)
                path.write_bytes(original)
        self.assertEqual(check_query(*args, None, "main", set()), [])
        self.assertTrue(check_query(*args, ISSUE, BRANCH, FILES))
        git(self.root, "switch", BRANCH)
        self.denied()

    def test_altered_task_wrong_parent_and_wrong_merge(self):
        path = self.root / TASK
        path.write_bytes(path.read_bytes() + b"\n")
        git(self.root, "add", TASK)
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()
        shutil.copyfile(ROOT / TASK, path)
        commit(self.root, {TASK}, "Restored but additional parent")
        self.denied()
        ordinary(self.root, BASE, self.head, 99903, BRANCH)
        self.denied()

    def test_hidden_edits_and_unsafe_modes(self):
        for name in (TASK, "README.md", "apps/api/src/apbra_api/tenant_report_session.py"):
            path = self.root / name
            original = path.read_bytes()
            git(self.root, "update-index", "--assume-unchanged", name)
            path.write_bytes(original + b"\n")
            self.denied()
            path.write_bytes(original)
            path.chmod(0o755)
            self.denied()
            path.chmod(0o644)
            git(self.root, "update-index", "--no-assume-unchanged", name)
        self.assertEqual(self.state()[0], ISSUER)

    def test_partial_deleted_empty_or_extra_path(self):
        self.issue()
        migration = self.root / MIGRATION
        migration.unlink()
        commit(self.root, FILES - {MIGRATION}, "Missing migration")
        self.denied()
        for name in ("apps/web/src/api.ts", MIGRATION):
            path = self.root / name
            path.write_bytes(b"  \n")
            git(self.root, "add", name)
            git(self.root, "commit", "--amend", "--no-edit")
            self.denied()
            path.write_bytes(b"# Fixture\n")
            git(self.root, "add", name)
        (self.root / "apps/web/src/api.ts").unlink()
        git(self.root, "add", "apps/web/src/api.ts")
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()
        git(self.root, "restore", "--source=HEAD^", "--worktree", "apps/web/src/api.ts")
        for name in ("apps/web/src/api.ts", "README.md"):
            with (self.root / name).open("ab") as stream:
                stream.write(b"\n")
        git(self.root, "add", "README.md", "apps/web/src/api.ts")
        git(self.root, "commit", "--amend", "--no-edit")
        self.denied()

    def test_static_inventory_grants_no_task(self):
        with tempfile.TemporaryDirectory() as folder:
            snapshot = Path(folder)
            shutil.copytree(self.root, snapshot, ignore=shutil.ignore_patterns(".git"), dirs_exist_ok=True)
            for branch, paths in ((ISSUER, PACKET), (BRANCH, FILES)):
                self.assertTrue(check_query(snapshot, self.checker, ISSUE, branch, paths))
