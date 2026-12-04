"""Run one complete module partition of the standard bootstrap discovery."""

import argparse
from collections import defaultdict
from pathlib import Path
import unittest


SHARDS = (1, 2, 3)
ROOT = Path(__file__).resolve().parents[1]


def cases(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from cases(item)
        else:
            yield item


def partitions(discovered):
    modules = defaultdict(list)
    identities = set()
    for test in cases(discovered):
        key = test.id()
        if key in identities:
            raise ValueError(f"Duplicate discovered bootstrap test: {key}")
        identities.add(key)
        modules[type(test).__module__].append(test)
    if len(modules) < len(SHARDS):
        raise ValueError("Bootstrap discovery cannot populate all shards")
    result = [[] for _ in SHARDS]
    for index, name in enumerate(sorted(modules)):
        result[index % len(SHARDS)].extend(modules[name])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=int, choices=SHARDS)
    args = parser.parse_args()
    loader = unittest.TestLoader()
    discovered = loader.discover(str(ROOT / "tests/bootstrap"))
    if loader.errors:
        parser.error("Bootstrap discovery failed:\n" + "\n".join(loader.errors))
    selected = partitions(discovered)[args.shard - 1]
    print(f"Governance shard {args.shard} of {len(SHARDS)}: {len(selected)} cases", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
    return int(not result.wasSuccessful())


WORKFLOW = ".github/workflows/bootstrap.yml"
WORKFLOW_SHA = "2d67bfa7e4b78a736707954bc6c1de7d1fb16f902b1e2c88f2b43b3f5a826c49"
PREVIOUS_WORKFLOW_SHA = "ae81f766235128ac4cd409549e2846d8dce1ea1893bff63d02455e5d64bb74d2"


def sha(data):
    from hashlib import sha256

    return sha256(data).hexdigest()


def previous_workflow(text):
    """Recover the exact v3 workflow for its historical checks."""
    if sha(text.encode()) != WORKFLOW_SHA:
        raise ValueError("Parallel governance workflow differs")
    setup, _, jobs = text.partition("  governance_tests_1:\n")
    _, _, remaining = jobs.partition("  api:\n")
    text = setup + "  api:\n" + remaining
    text = text.replace("      - name: Retain bounded checker evidence\n",
                        "      - name: Exercise positive and negative tests\n"
                        "        run: python -m unittest discover -s tests/bootstrap -v\n"
                        "      - name: Retain bounded checker evidence\n", 1)
    text = text.replace("    needs: [governance, governance_tests_1, governance_tests_2, governance_tests_3]\n",
                        "    needs: governance\n")
    text = text.replace("    needs: [governance, governance_tests_1, governance_tests_2, governance_tests_3, api, web]\n",
                        "    needs: [governance, api, web]\n")
    for index in SHARDS:
        text = text.replace(f"      SHARD_{index}_RESULT: ${{{{ needs.governance_tests_{index}.result }}}}\n", "", 1)
        text = text.replace(f'          test "$SHARD_{index}_RESULT" = success\n', "", 1)
    if sha(text.encode()) != PREVIOUS_WORKFLOW_SHA:
        raise ValueError("Immutable v3 workflow preimage differs")
    return text


def physical_scope(root, reader, meta, base, branch, paths):
    """Verify one direct or hosted child, or its ordinary protected-main release."""
    reader["require_checkout"](root, meta)
    git, ref, changed = (meta[k] for k in ("git", "ref", "changed"))
    main, head = ref(root, meta["MAIN"]), ref(root, "HEAD")
    raw = lambda directory, path: (directory / path).read_bytes()
    if (not meta["ancestor"](root, base, main) or not meta["ancestor"](root, main, head)
            or git(root, "status", "--porcelain", "--untracked-files=all", "-z")
            or not meta["matches_commit"](root, paths, head, raw)):
        raise ValueError("Parallel governance requires exact clean entries on protected history")
    parents = reader["parents"](root, git, head)
    if main == base:
        import os

        direct = git(root, "branch", "--show-current").decode().strip()
        reported = os.environ.get("GITHUB_HEAD_REF")
        context = reported == branch and os.environ.get("GITHUB_BASE_REF") == "main"
        if ((direct == branch and parents == [main] and (not reported or context))
                or (not direct and len(parents) == 2 and context
                    and os.environ.get("PR_HEAD_SHA") == parents[1])):
            if meta["candidate_head"](root, main, paths, raw):
                return {head}, True
    else:
        release = reader["first_touch"](root, meta, base, main, paths)
        if (release and reader["parents"](root, git, release)[0] == base
                and meta["owner_merge"](root, release, branch, paths)
                and meta["matches_commit"](root, paths, release, raw)
                and not reader["first_touch"](root, meta, release, main, paths)
                and not reader["first_touch"](root, meta, main, head, paths)):
            covered = git(root, "rev-list", "--ancestry-path", release + ".." + head).decode().split()
            return {release, reader["parents"](root, git, release)[1], *covered}, False
    raise ValueError("Parallel governance requires its exact candidate or ordinary release")


V3_TEST = "tests/bootstrap/test_ci_browser_registration_v3_scope.py"


# Exact, literal inverses for the two historical test consumers.
V3_ASSERTIONS = {
    "test_ci_browser_registration_v3_scope.py": (
        b"        if 'PARALLEL_WORKFLOW_SHA' in H:\n"
        b"            self.assertIn('V3 approved workflow bytes differ', faults)\n"
        b'            with tempfile.TemporaryDirectory() as folder:\n'
        b'                snapshot = self.minimal_root(folder)\n'
        b"                workflow = snapshot / '.github/workflows/bootstrap.yml'\n"
        b'                workflow.parent.mkdir(parents=True, exist_ok=True)\n'
        b'                workflow.write_text(v3_workflow_fixture())\n'
        b"                for name in H['REG_FIXTURES']:\n"
        b'                    target = snapshot / name\n'
        b'                    target.parent.mkdir(parents=True, exist_ok=True)\n'
        b'                    shutil.copyfile(ROOT / name, target)\n'
        b"                with patch.dict(H['errors'].__globals__, {'ancestor': lambda *args: True}):\n"
        b"                    self.assertIn('V3 registration test-fixture phase differs',\n"
        b"                                  H['errors'](snapshot, None, None, {}, H['R'], H['G']))\n"
        b'        else:\n'
        b"            self.assertIn('V3 registration test-fixture phase differs',faults)\n",
        b"        self.assertIn('V3 registration test-fixture phase differs',faults)\n",
        "049e83c3e801a1b52e83c538b09758e306cb744bb2174871f417b850a20b2f35",
    ),
    "test_recovered_native_registration_scope.py": (
        b'            current = (ROOT / name).read_bytes()\n'
        b'            if name == "scripts/check_ci_browser_registration_v3.py" and "parallel_helper_preimage" in (H["V3"] or {}):\n'
        b'                current = H["V3"]["parallel_helper_preimage"](current)\n'
        b'            self.assertEqual(current, subprocess.check_output(\n',
        b'            self.assertEqual((ROOT/name).read_bytes(),subprocess.check_output(\n',
        "64d79dfd6207262f530a88ff76f1d626b66b4b5bdba39bd64758f7bad89210fd",
    ),
}


def previous_v3_test(name, data):
    replacement, expected, digest = V3_ASSERTIONS[name]
    if data.count(replacement) != 1:
        raise ValueError("Missing or ambiguous v3 assertion adapter")
    previous = data.replace(replacement, expected, 1)
    if name == "test_ci_browser_registration_v3_scope.py":
        previous, _, _ = previous.partition(b"\n\n# APBRA-85 parallel governance checks.\n")
        previous += b"\n\nif __name__ == '__main__':\n    unittest.main()\n"
        previous = previous.replace(b"        self.text = v3_workflow_fixture()",
                                    b"        self.text = (ROOT / '.github/workflows/bootstrap.yml').read_text()", 1)
        previous = b"".join(line for line in previous.splitlines(keepends=True)
                            if line.strip() != b"elif name == '.github/workflows/bootstrap.yml':target.write_text(v3_workflow_fixture())")
    else:
        previous = previous.replace(
            b'            if "PARALLEL_WORKFLOW_SHA" in H["V3"]:\n'
            b"                self.assertIn('V3 approved workflow bytes differ', current_faults)\n"
            b"            else:\n"
            b"                self.assertIn('V3 registration test-fixture phase differs',current_faults)\n",
            b"            self.assertIn('V3 registration test-fixture phase differs',current_faults)\n", 1)
    if sha(previous) != digest:
        raise ValueError("Immutable v3 test preimage differs")
    return previous


def historical_view(root, reader, meta, covered, base, paths, contents):
    """Project only the authenticated checkout's changed historical entries."""
    git, ref, changed, matches = (meta[k] for k in ("git", "ref", "changed", "matches_commit"))
    before = {path: git(root, "show", base + ":" + path) for path in paths}
    actual = {path: (root / path).read_bytes() for path in paths}

    def overlay(directory, revision):
        return paths if directory == root and ref(directory, revision) in covered else set()

    def raw(directory, path):
        current = contents(directory, path)
        return before[path] if directory == root and path in paths and current == actual[path] else current

    def prior_changed(directory, lower, upper):
        delta = changed(directory, lower, upper)
        left, right = overlay(directory, lower), overlay(directory, upper)
        if left or right:
            delta = delta - paths | (changed(directory, base if left else lower,
                                            base if right else upper) & paths)
        return delta

    def prior_matches(directory, expected, revision, read):
        restored = expected & overlay(directory, revision)

        def pretend(path_root, path):
            data = read(path_root, path)
            return before[path] if path_root == root and path in paths and data == actual[path] else data

        return (matches(directory, restored, base, pretend)
                and matches(directory, expected - restored, revision, pretend))

    return reader, dict(meta, changed=prior_changed, matches_commit=prior_matches), raw


if __name__ == "__main__":
    raise SystemExit(main())
