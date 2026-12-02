"""Exercise the post-PR207 governance and invitation orders in disposable Git histories."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from test_foundry_isolated_copy_scope import PRODUCT as COPY_BRANCH, product_candidate
from test_foundry_report_documentation_scope import check_query, commit, hosted_checkout, ordinary
from test_native_invitation_release_readback import (
    CHECKER, FROZEN, INVITE, INVITE_PATHS, MAIN, OVERLAP, OWNER_MERGE, PIN, WRAPPER,
    ancestry_commit, candidate as refresh_invitation, git, point_main, ref,
)


ROOT = Path(__file__).resolve().parents[2]
BASE = "e012351b34b49518319025207fa1a3a53fbf9afb"
ISSUER = "agent/APBRA-DEVOPS/APBRA-85-post-foundry-invitation-release"
TASK = "tasks/APBRA-85-post-foundry-invitation-release.json"
PACKET = {WRAPPER, TASK, "tests/bootstrap/test_post_foundry_invitation_release.py"}
# Independently composed original invitation and PR205 entries on the accepted base.
SERVER_MODULE_BLOB = "85264581df34b31bf486d70ed917abdf901da6c7"
CLIENT_MODULE_BLOB = "eebfc7f0458c3ce158922ec1d3a1cb37875e6bc4"
SHARED = {
    "apps/api/src/apbra_api/api.py": SERVER_MODULE_BLOB,
    "apps/web/src/api.ts": CLIENT_MODULE_BLOB,
}


@contextmanager
def issuer_fixture():
    with tempfile.TemporaryDirectory(prefix="apbra-invitation-order-") as directory:
        root = Path(directory)
        git(root, "init", "-q", "-b", "main")
        git(root, "fetch", "--no-tags", str(ROOT), BASE + ":" + MAIN,
            FROZEN + ":refs/fixtures/frozen-invitation")
        git(root, "reset", "--hard", BASE)
        git(root, "switch", "-c", ISSUER)
        # Preserve this historical fixture after a later qualified checker extension.
        issued = git(ROOT, "log", "--first-parent", "--diff-filter=A", "--format=%H",
                     MAIN, "--", TASK).decode().splitlines()
        for path in PACKET:
            content = git(ROOT, "show", issued[-1] + ":" + path) if issued else (ROOT / path).read_bytes()
            (root / path).write_bytes(content)
        head = commit(root, PACKET, "Synthetic post-Foundry invitation governance candidate")
        yield root, head, runpy.run_path(root / CHECKER)


@patch.dict(os.environ, GITHUB_HEAD_REF="", GITHUB_BASE_REF="", PR_HEAD_SHA="")
class PostFoundryInvitationRelease(unittest.TestCase):
    def assert_allowed(self, root, checker):
        context = checker["delivery_context"](root)
        self.assertEqual(check_query(root, checker, *context), [])

    def assert_denied(self, root, checker):
        context = checker["delivery_context"](root)
        faults = check_query(root, checker, *context)
        self.assertTrue(faults, context)
        self.assertFalse(any(error.startswith("Checker failure:") for error in faults), faults)

    def assert_browser_history(self, root, checker):
        context = checker["delivery_context"](root)
        paths = checker["pn"]["qualified_paths"](root, checker, *context, OVERLAP, PIN)
        self.assertEqual(set(OVERLAP) & paths, set(OVERLAP))

    def test_registration_accepts_only_its_three_files_and_authentic_checkout(self):
        with issuer_fixture() as (root, head, checker):
            state = checker["pn"]["post_foundry_order_state"]
            task = json.loads((root / TASK).read_bytes())
            self.assertEqual((task["task_id"], task["branch"], task["base_commit"]), ("APBRA-85", ISSUER, BASE))
            self.assertCountEqual(task["allowed_paths"], PACKET)
            self.assertEqual(checker["delivery_context"](root), ("APBRA-85", ISSUER, PACKET))
            self.assertTrue(state(root)["selected"])
            self.assert_allowed(root, checker)
            for issue, proposed in (("APBRA-184", PACKET), ("APBRA-85", PACKET - {TASK}),
                                    ("APBRA-85", PACKET | {"README.md"})):
                with self.subTest(issue=issue, paths=sorted(proposed)):
                    self.assertTrue(check_query(root, checker, issue, ISSUER, proposed))
            hosted_checkout(root, BASE, head)
            with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
                self.assert_allowed(root, checker)
                with patch.dict(os.environ, PR_HEAD_SHA=FROZEN):
                    self.assert_denied(root, checker)

    def test_attached_and_detached_invitation_preserve_both_products(self):
        with issuer_fixture() as (root, issuer_head, checker):
            issuer = ordinary(root, BASE, issuer_head, 99971, ISSUER)
            head = refresh_invitation(root, issuer)
            state = checker["pn"]["post_foundry_order_state"]
            self.assertEqual(git(root, "show", "-s", "--format=%P", head).decode().split(), [FROZEN, issuer])
            changes = git(root, "diff", "--no-renames", "--name-only", issuer, head).decode().splitlines()
            self.assertCountEqual(changes, INVITE_PATHS)
            frozen_paths = sorted(INVITE_PATHS - SHARED.keys())
            self.assertEqual(len(frozen_paths), 26)
            self.assertEqual(git(root, "ls-tree", "-rz", head, "--", *frozen_paths),
                             git(root, "ls-tree", "-rz", FROZEN, "--", *frozen_paths))
            for path, expected in SHARED.items():
                self.assertEqual(git(root, "ls-tree", head, "--", path).decode().strip(),
                                 f"100644 blob {expected}\t{path}")
            self.assertTrue(state(root)["candidate"])
            self.assertIsNone(state(root)["release"])
            self.assert_allowed(root, checker)
            self.assert_browser_history(root, checker)
            hosted_checkout(root, issuer, head)
            with patch.dict(os.environ, GITHUB_HEAD_REF=INVITE, GITHUB_BASE_REF="main", PR_HEAD_SHA=head):
                self.assertTrue(state(root)["candidate"])
                self.assert_allowed(root, checker)
                self.assert_browser_history(root, checker)
                with patch.dict(os.environ, PR_HEAD_SHA=issuer_head):
                    self.assert_denied(root, checker)

    def test_preexisting_seven_file_scope_in_both_invitation_release_orders(self):
        for copy_first in (True, False):
            with self.subTest(copy_first=copy_first), issuer_fixture() as (root, issuer_head, checker):
                issuer = ordinary(root, BASE, issuer_head, 99971, ISSUER)
                main = issuer
                if copy_first:
                    main = ordinary(root, main, product_candidate(root, main), 99972, COPY_BRANCH)
                prior = main
                invitation_head = refresh_invitation(root, prior)
                release = ordinary(root, prior, invitation_head, 185, INVITE)
                main = release
                if not copy_first:
                    main = ordinary(root, main, product_candidate(root, main), 99972, COPY_BRANCH)
                state = checker["pn"]["post_foundry_order_state"](root)
                self.assertEqual((state["main"], state["issuer"], state["release"], state["prior"]),
                                 (main, issuer, release, prior))
                self.assertFalse(state["candidate"])
                self.assert_allowed(root, checker)
                self.assert_browser_history(root, checker)

    def test_release_rejects_changed_entries_and_false_inner_or_outer_ancestry(self):
        with issuer_fixture() as (root, issuer_head, checker):
            issuer = ordinary(root, BASE, issuer_head, 99971, ISSUER)
            head = refresh_invitation(root, issuer)
            tree = ref(root, head + "^{tree}")
            reversed_head = ancestry_commit(root, tree, [issuer, FROZEN], "Reordered source parents", github=False)
            invalid = {
                "reversed refresh": ancestry_commit(root, tree, [issuer, reversed_head], OWNER_MERGE),
                "wrong PR": ancestry_commit(root, tree, [issuer, head], OWNER_MERGE.replace("#185", "#186")),
                "ordinary actor missing": ancestry_commit(root, tree, [issuer, head], OWNER_MERGE, github=False),
            }
            for path, baseline in ((path, source) for path in SHARED for source in (FROZEN, issuer)):
                git(root, "reset", "--hard", head)
                git(root, "restore", "--source=" + baseline, "--worktree", "--staged", "--", path)
                changed = git(root, "write-tree").decode().strip()
                inner = ancestry_commit(root, changed, [FROZEN, issuer], "One source contribution removed", github=False)
                invalid[(path, baseline)] = ancestry_commit(root, changed, [issuer, inner], OWNER_MERGE)
            git(root, "reset", "--hard", head)
            git(root, "update-index", "--chmod=+x", "--", "apps/api/src/apbra_api/native_invitations.py")
            changed = git(root, "write-tree").decode().strip()
            inner = ancestry_commit(root, changed, [FROZEN, issuer], "Changed frozen file mode", github=False)
            invalid["mode"] = ancestry_commit(root, changed, [issuer, inner], OWNER_MERGE)
            git(root, "reset", "--hard", head)
            for description, bad in invalid.items():
                with self.subTest(description=description):
                    point_main(root, bad)
                    self.assert_denied(root, checker)

    def test_dirty_product_and_later_reverted_authority_stay_denied(self):
        with issuer_fixture() as (root, issuer_head, checker):
            issuer = ordinary(root, BASE, issuer_head, 99971, ISSUER)
            invitation_head = refresh_invitation(root, issuer)
            with (root / "apps/api/src/apbra_api/native_invitations.py").open("ab") as file:
                file.write(b"\n# Uncommitted test mutation.\n")
            self.assert_denied(root, checker)
            git(root, "restore", "--worktree", "--", "apps/api/src/apbra_api/native_invitations.py")
            release = ordinary(root, issuer, invitation_head, 185, INVITE)
            branch = "agent/APBRA-DEVOPS/APBRA-85-unrelated-fixture"
            authority = "tasks/APBRA-184-native-invitations.json"
            git(root, "switch", "-c", branch, release)
            with (root / authority).open("ab") as file:
                file.write(b"\n")
            modified = ordinary(root, release, commit(root, {authority}, "Changed registered bytes"), 99973, branch)
            self.assert_denied(root, checker)
            git(root, "switch", "-C", branch, modified)
            git(root, "restore", "--source=" + release, "--staged", "--worktree", "--", authority)
            restored = ordinary(root, modified, commit(root, {authority}, "Restored registered bytes"), 99974, branch)
            self.assertEqual(ref(root, restored + ":" + authority), ref(root, release + ":" + authority))
            self.assert_denied(root, checker)

    def test_missing_and_unsafe_wrappers_are_denied_only_after_the_order_enters_scope(self):
        with issuer_fixture() as (root, head, checker):
            state = checker["pn"]["post_foundry_order_state"]
            point_main(root, PIN)
            self.assertEqual(git(root, "ls-tree", PIN, "--", WRAPPER), b"")
            wrapper = root / WRAPPER
            self.assertFalse(os.path.lexists(wrapper))
            self.assertIsNone(state(root))

            point_main(root, BASE)
            git(root, "switch", ISSUER)
            self.assertEqual(ref(root), head)
            self.assertTrue(state(root)["selected"])
            wrapper.unlink()
            with self.assertRaisesRegex(ValueError, "Unsafe invitation-order checker"):
                state(root)
            wrapper.symlink_to("check_bootstrap.py")
            self.assertTrue(wrapper.is_file())
            with self.assertRaisesRegex(ValueError, "Unsafe invitation-order checker"):
                state(root)
            git(root, "restore", "--worktree", "--", WRAPPER)
            self.assertTrue(state(root)["selected"])

    def test_only_the_published_first_submission_can_parent_the_corrected_governance_tip(self):
        first = "6c2a4a41a61137147088c47c0934161fe601e151"
        first_tree = "c766d3d12eef37651977cda928441167ea17cde0"
        with issuer_fixture() as (root, original, checker):
            state = checker["pn"]["post_foundry_order_state"]
            git(root, "fetch", "--no-tags", str(ROOT), first + ":refs/fixtures/pr208-first")
            self.assertEqual(ref(root, first + "^{tree}"), first_tree)
            self.assertEqual(git(root, "show", "-s", "--format=%P", first).decode().split(), [BASE])
            tree = ref(root, original + "^{tree}")
            tip = ancestry_commit(root, tree, [first], "Correct retained first submission", github=False)
            expected = {WRAPPER, "tests/bootstrap/test_post_foundry_invitation_release.py"}
            self.assertCountEqual(git(root, "diff", "--name-only", first, tip).decode().splitlines(), expected)
            git(root, "switch", "-C", ISSUER, tip)
            self.assertTrue(state(root)["selected"])
            self.assert_allowed(root, checker)
            hosted_checkout(root, BASE, tip)
            with patch.dict(os.environ, GITHUB_HEAD_REF=ISSUER, GITHUB_BASE_REF="main", PR_HEAD_SHA=tip):
                self.assertTrue(state(root)["selected"])
                self.assert_allowed(root, checker)
            merged = ordinary(root, BASE, tip, 208, ISSUER)
            self.assertEqual(state(root)["issuer"], merged)
            self.assertIsNone(state(root)["release"])
            self.assert_allowed(root, checker)

            point_main(root, BASE)
            git(root, "switch", "-C", ISSUER, first)
            (root / TASK).unlink()
            withdrawn = commit(root, {TASK}, "Withdraw governance contract temporarily")
            lookalike = ancestry_commit(root, first_tree, [BASE], "Alternate first submission", github=False)
            self.assertNotEqual(lookalike, first)
            for label, parent in (("same first tree", lookalike), ("reverted governance", withdrawn)):
                with self.subTest(label=label):
                    bad = ancestry_commit(root, tree, [parent], "Restore identical final files", github=False)
                    git(root, "switch", "-C", ISSUER, bad)
                    self.assertEqual(ref(root, bad + "^{tree}"), tree)
                    self.assert_denied(root, checker)
                    ordinary(root, BASE, bad, 208, ISSUER)
                    self.assert_denied(root, checker)
                    point_main(root, BASE)
