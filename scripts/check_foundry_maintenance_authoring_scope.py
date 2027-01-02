"""Verify the Foundry maintenance tool release and the pinned HTTP binding correction."""

AUTHOR_BASE = "473feb6a44857133774938384d5f4a87ea5d80e7"
AUTHOR_LABEL_ISSUER = "2598da16b62c32480762537bc88a24264b8d1f46"
AUTHOR_LABEL_ISSUER_HEAD = "0389a3399c87b03083e21375e020865e9bcdda0b"
AUTHOR_LABEL_PRODUCT_HEAD = "42bcd86b914f871a349527e84c4af06672c73a8f"
AUTHOR_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-maintenance-authoring-tool"
AUTHOR_ISSUER = AUTHOR_PRODUCT + "-issuance-r2"
AUTHOR_TASK = "tasks/APBRA-160-foundry-maintenance-authoring-tool.json"
AUTHOR_HELPER = "scripts/check_foundry_maintenance_authoring_scope.py"
AUTHOR_TEST = "tests/bootstrap/test_foundry_maintenance_authoring_scope.py"
AUTHOR_PINS = {AUTHOR_TASK: "0b4aaa1ff0531224ecc71fd74defe639b5929d55dfd408ad7bcb52397489ca4b", AUTHOR_TEST: "512c4637c4d977f2857b6b2cf7adedeff0f940880eda20f15b19fbe18a1b3594"}
AUTHOR_PACKET = AUTHOR_PINS.keys() | {WRAPPER, AUTHOR_HELPER}
AUTHOR_PATHS = frozenset(
    "apps/foundry_maintenance_author/" + path
    for path in ("authoring.py", "function_app.py", "host.json", "receipt.py", "requirements.txt",
                 "tests/test_authoring_and_receipt.py")
)

AUTHOR_CORRECTION_BASE = "135af2d41c6221af86c6243c023f2c66fd1d623f"
AUTHOR_CORRECTION_HEAD = "2013bb9e16c9314ba211cb7adaa1ae445e1fd2ab"
AUTHOR_CORRECTION_TREE = "e4173111290edae28133010bdcfd7b324c6be636"
AUTHOR_CORRECTION_BRANCH = AUTHOR_PRODUCT + "-fixture-correction"
AUTHOR_CORRECTION_TASK = "tasks/APBRA-160-foundry-maintenance-authoring-fixture-correction.json"
AUTHOR_CORRECTION_TEST = "tests/bootstrap/test_foundry_maintenance_authoring_fixture_correction_scope.py"
AUTHOR_CORRECTION_PATHS = frozenset({WRAPPER, AUTHOR_HELPER, AUTHOR_CORRECTION_TASK, AUTHOR_CORRECTION_TEST})
AUTHOR_CORRECTION_PINS = {
    AUTHOR_CORRECTION_TASK: "f8726c11e3f33c0fc35982169c00c5e032727f4e19238bf51d5b6ea454d40116",
    AUTHOR_CORRECTION_TEST: "59d83c2a51e422aca163d2449500b1dd2cc011bd39d7a0c570ebee4a95aa32f2",
}
AUTHOR_OLD_WRAPPER = "0a42c8c82e9594546c2ab200f599d58fa6951f8c68ff47a44a885c75e5effc8e"
AUTHOR_OLD_SEAL = "4a7a2ed7fe1415370303dfa0409a92239655ea531d0466ca365762e62bab9681"
AUTHOR_OLD_HELPER = "a5dd86ef0d5dc29055893b05540b18b82c7822c07a50469d591a3326f067485b"
AUTHOR_FROZEN_FILES = {
    "apps/foundry_maintenance_author/" + path: digest
    for path, digest in {
        "authoring.py": "a8ab9d2634bdb5bd557ffb23b5e0954db333d7930027bc8e18181d1cce107d32",
        "function_app.py": "702c96a09649372ec0811660d7147d2ae37d242abbbc4959bfe237a15ee79391",
        "host.json": "ef1da03ed51f78fb51ab25f752ba3020fc0511dac7a23aaed0bb61e34634c639",
        "receipt.py": "dd7c199c5b2e720ef6530185a8ed6aa5bea978e24ff83cc97806a6b7fe3132f5",
        "requirements.txt": "87ce0f7ea1a3c9ef67333dd6dc44a614532efddd21262b225470ca4de4c6e85f",
        "tests/test_authoring_and_receipt.py": "cd2e3a48474639113778d96cb7c96b46e0ab0a3c94c2eda2eb2d448e04b03a22",
    }.items()
}
AUTHOR_INVENTORY = "maintenance-authoring-static-inventory"

# The protected PR223 and PR224 trees remain independent historical witnesses
# after their authoring checker and HTTP binding files have successors.
AUTHOR_CORRECTION_RELEASE = "33f24c5aeb405bf3dacbd61b4fa8be2516bb3468"
AUTHOR_CORRECTION_RELEASE_HEAD = "1b043682e8d2aa2581e9b0008dd91ff1faa78518"
AUTHOR_CORRECTION_RELEASE_TREE = "38e734284c70236a8663c77139874dadc893b182"
AUTHOR_CORRECTION_WRAPPER = "da6f13779d4342d60e499b0f9dc5efe8d9e58c41173ad503c07a97296759dfc3"
AUTHOR_CORRECTION_HELPER = "b5125a1718936d23cbbec471f43e8c9286637e8e0aeb838291edf89cec405ab3"
INDEX_BASE = "e4b41c98537b665edfb8890c868bd1eac2542baa"
INDEX_BASE_HEAD = "c9f38f0977638523c94b7ae215677309f1e9f023"
INDEX_BASE_TREE = "fd3843dcceb3d625eb6350a866a487e4de4d8b0d"
INDEX_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-maintenance-mcp-indexing"
INDEX_ISSUER = INDEX_PRODUCT + "-issuance"
INDEX_TASK = "tasks/APBRA-160-foundry-maintenance-mcp-indexing-20261207.json"
INDEX_TEST = "tests/bootstrap/test_foundry_maintenance_mcp_indexing_scope.py"
INDEX_PINS = {
    INDEX_TASK: "3a4df6122f4367e337c91ed7aef1e40470da35852396ba00a10c5ffad776414f",
    INDEX_TEST: "395d62cb804fdb1a02431988b85d9cbd90f60e6ff5003e0e6d8556d17c692eb2",
}
INDEX_PACKET = frozenset(INDEX_PINS) | {WRAPPER, AUTHOR_HELPER}
INDEX_PRODUCT_PINS = {
    "apps/foundry_maintenance_author/function_app.py":
        "12ee478fbe4eecd33cea74d4cbc47fc81a0396a32b1b0e44e3627b82abbb1449",
    "apps/foundry_maintenance_author/tests/test_authoring_and_receipt.py":
        "871b529125ceedb32038b2d425683421b7c1be1c541a9413c7b99d9c92f0cff4",
}

# APBRA-160. Read the earlier registration and binding repair from their actual
# releases when the new registration must replace the two checker files.
INDEX_RELEASE = "37e678ce79a1859231fce44a16c9038dc99f38d2"
INDEX_HEAD = "c6c8854b46c0046d1660d409aac22893d5d0aedc"
INDEX_TREE = "9d571899eb292716724327e1cc5a3ecbefb0be59"
INDEX_WRAPPER = "cd11e926f6e5f3536d26ad1fe3e6f0d3a3ca1f5847025d2505574783e83021b4"
INDEX_HELPER = "a5d74a0f3172d1f7b5c1133400aa79e09c9b2a2bef518315eb97cb6e6915ad6e"
TENANT_BASE = "6ed059636b22ab1fdab3591c20bb4eacfe9a44ab"
TENANT_BASE_HEAD = "c9b0914b4bfac41883e4978daa04857ec3ee6d93"
TENANT_BASE_TREE = "b399c58a30612f82c20c4965c276b85badcf6415"
TENANT_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-tenant-foundry-direct"
TENANT_ISSUER = TENANT_PRODUCT + "-issuance"
TENANT_TASK = "tasks/APBRA-160-tenant-foundry-direct-20261222.json"
TENANT_TEST = "tests/bootstrap/test_tenant_foundry_direct_scope.py"
TENANT_PINS = {
    TENANT_TASK: "ea7bbc7d04e555287869f8a81c13f2a6bbdc66f56f6e26c399139718d4de3f9e",
    TENANT_TEST: "e36a8e08c0347b76b431a980c17d512191593e6534cef53f7952e9501c1fd9a5",
}
TENANT_PACKET = frozenset(TENANT_PINS) | {WRAPPER, AUTHOR_HELPER}
TENANT_REGRESSION = "apps/api/tests/test_tenant_foundry_direct.py"
TENANT_EXISTING = frozenset({
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py",
    "apps/api/src/apbra_api/foundry_v10_report_transport.py",
    "apps/api/src/apbra_api/native_response_api.py",
})
TENANT_FILES = TENANT_EXISTING | {TENANT_REGRESSION}

# The inventory correction replaces both checker files of the real PR227.
# Compare that first release with its own tree, never with the replacement.
TENANT_ISSUED = "57b233b309393a183e881141dc3b5dbf96ade5de"
TENANT_ISSUED_HEAD = "c3f87d8712fce790cb567277bce501de20cde844"
TENANT_ISSUED_TREE = "6404eae42a674572c4f4fdf535ae44fdf143eae6"
TENANT_ISSUED_WRAPPER = "b46226df00816b0892362cc7daca2b8eb563ba7d5c92e36cdae5ff35503e623c"
TENANT_ISSUED_HELPER = "9cebaf84cbc16b620b58642949a00c5ab9f272aeaf4800fea539f709342f3e43"
INVENTORY_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-tenant-foundry-inventory"
INVENTORY_TASK = "tasks/APBRA-160-tenant-foundry-inventory.json"
INVENTORY_TEST = "tests/bootstrap/test_tenant_foundry_inventory_scope.py"
INVENTORY_PINS = {
    INVENTORY_TASK: "2788637d6e9cf97f62d69472eab434795eeb0925c1aea8b3db82641e5d8aa48d",
    INVENTORY_TEST: "98d067d0997c1eb9c6db3eaf997e4f709e2bb5bf98f0d5be8818cec45fcbe4c7",
}
INVENTORY_PACKET = frozenset(INVENTORY_PINS) | {WRAPPER, AUTHOR_HELPER}
TENANT_INVENTORY = "tenant-agent-static-inventory"
TENANT_FROZEN = {
    "apps/api/src/apbra_api/foundry_v10_demo_receiver.py":
        "252a976afff8766d4c5ac5bcbf4707bc0470a866eb9f714837f9d4a5d1db6687",
    "apps/api/src/apbra_api/foundry_v10_report_transport.py":
        "0266d79e26c81994b5b11540985428cda4ff6160ae9dea57ff81ad9b4f017200",
    "apps/api/src/apbra_api/native_response_api.py":
        "364c8284daf98a94730dc10a169f572ed7f1f9f414572cff311a08b3993057d5",
    TENANT_REGRESSION: "74430ec58788f36551ef23cbf1731fcc7d2df69feaacd80cece84918a402dec1",
}


# The tenant compatibility change follows the real PR228 and PR229 merges.
# The prior checker and regression remain verifiable at their original trees.
INVENTORY_RELEASE = "e9a4e0e00a9db4a9bbfc3be916fb1509e50001da"
INVENTORY_HEAD = "12cebe7c9615e4f5b03d576b094416fd7f7c00af"
INVENTORY_TREE = "0ee52efd4a757066541d79696f13d3d1dbcea246"
INVENTORY_WRAPPER = "5d0a245cb222d8f3e81521f1c54b67fc1a5f2b3e3bb87df06b6f9b4a6296d224"
INVENTORY_HELPER = "c548a3c3e55a4b0a2d6ea866a56356d63c0e7cd304616c40e2c62eeba95ae476"
COMPAT_BASE = "c9d875b9f66f28fbc611240288ddb7343f7b5a14"
COMPAT_BASE_HEAD = "e0ef62a40c71cef3e5c42bb832275b0fd0bface5"
COMPAT_BASE_TREE = "c831c4e7698a2833e7cbc47214528db1cee12b93"
COMPAT_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-tenant-v4-compatibility"
COMPAT_ISSUER = COMPAT_PRODUCT + "-issuance"
COMPAT_TASK = "tasks/APBRA-160-tenant-v4-compatibility-20261223.json"
COMPAT_TEST = "tests/bootstrap/test_tenant_v4_compatibility_scope.py"
COMPAT_PINS = {
    COMPAT_TASK: "7bbddbd89c096f0a52a7d3277e06bcb78e0d41965793ea0bf47537139aa3a195",
    COMPAT_TEST: "5f0bc745d40912508ad0b39bd098667983bf7c345195e970908fc348df08ac9a",
}
COMPAT_PACKET = frozenset(COMPAT_PINS) | {WRAPPER, AUTHOR_HELPER}
COMPAT_TESTS = "apps/api/tests/test_foundry_v10_report_transport.py"
COMPAT_ADDITIONAL = frozenset({"apps/api/src/apbra_api/model_provider.py", COMPAT_TESTS})
COMPAT_FILES = COMPAT_ADDITIONAL | {"apps/api/src/apbra_api/foundry_v10_report_transport.py"}


def compatibility_present(root):
    return any(os.path.lexists(root / name) for name in COMPAT_PINS)


def compatibility_task(root):
    if not tenant_inventory_present(root) or not author_exact_files(root, COMPAT_PINS):
        raise ValueError("Missing tenant inventory or changed compatibility registration")
    task = json.loads((root / COMPAT_TASK).read_bytes())
    if (task["task_id"], task["base_commit"], task["branch"], set(task["allowed_paths"])) != (
            REPORT_DOCS_ISSUE, COMPAT_BASE, COMPAT_PRODUCT, COMPAT_FILES):
        raise ValueError("Unexpected v4 compatibility scope")
    return task


def compatibility_transition(root, reader, meta, raw, main, head):
    """One registration on PR229, then one separately issued product child."""
    compatibility_task(root)
    git, ref, delta = meta["git"], meta["ref"], meta["changed"]
    parents = reader["parents"]
    if (not meta["ancestor"](root, COMPAT_BASE, main)
            or parents(root, git, INVENTORY_RELEASE) != [TENANT_ISSUED, INVENTORY_HEAD]
            or ref(root, INVENTORY_RELEASE + "^{tree}") != INVENTORY_TREE
            or parents(root, git, COMPAT_BASE) != [INVENTORY_RELEASE, COMPAT_BASE_HEAD]
            or ref(root, COMPAT_BASE + "^{tree}") != COMPAT_BASE_TREE
            or not author_exact_entries(root, git, INVENTORY_RELEASE, INVENTORY_PINS | {
                WRAPPER: INVENTORY_WRAPPER, AUTHOR_HELPER: INVENTORY_HELPER})
            or not author_exact_entries(root, git, COMPAT_BASE, TENANT_FROZEN)):
        raise ValueError("Compatibility requires the original PR228 and PR229 entries")

    issued = released = active = None
    previous = COMPAT_BASE
    covered = {}
    watched = COMPAT_PACKET | COMPAT_FILES
    for revision in git(root, "rev-list", "--first-parent", "--reverse",
                        COMPAT_BASE + ".." + main).decode().split():
        lineage = parents(root, git, revision)
        if not lineage or lineage[0] != previous:
            raise ValueError("Unexpected compatibility ancestry")
        changes = delta(root, previous, revision)
        if changes & watched:
            if (previous == COMPAT_BASE and changes == COMPAT_PACKET
                    and meta["owner_merge"](root, revision, COMPAT_ISSUER, COMPAT_PACKET)
                    and meta["matches_commit"](root, COMPAT_PACKET, revision, raw)):
                issued = revision
            elif (previous == issued and changes == COMPAT_FILES
                  and meta["owner_merge"](root, revision, COMPAT_PRODUCT, COMPAT_FILES)
                  and meta["matches_commit"](root, COMPAT_FILES, revision, raw)):
                released = revision
            else:
                raise ValueError("Unissued v4 compatibility transition")
        if released:
            covered[revision] = COMPAT_ADDITIONAL
            if len(lineage) == 2 and ref(root, revision + "^{tree}") == ref(root, lineage[1] + "^{tree}"):
                covered[lineage[1]] = COMPAT_ADDITIONAL
        previous = revision

    if not issued:
        if main != COMPAT_BASE or not docs_checkout_candidate(
                root, reader, meta, raw, main, COMPAT_ISSUER, COMPAT_PACKET):
            raise ValueError("Compatibility registration requires an exact PR229 child")
        active = COMPAT_ISSUER
    elif delta(root, main, head) & watched:
        if released or main != issued or not docs_checkout_candidate(
                root, reader, meta, raw, main, COMPAT_PRODUCT, COMPAT_FILES):
            raise ValueError("Only the issued three-file compatibility successor is eligible")
        active = COMPAT_PRODUCT

    changed = bool(released or active == COMPAT_PRODUCT)
    required = TENANT_FILES | watched
    unchanged = TENANT_FILES - COMPAT_FILES if changed else TENANT_FILES | COMPAT_FILES
    if (any(not safe(root, path) or (root / path).stat().st_mode & 0o111 for path in required)
            or not meta["matches_commit"](root, required, head, raw)
            or not meta["matches_commit"](root, unchanged, COMPAT_BASE, raw)):
        raise ValueError("Unsafe v4 compatibility entry or changed predecessor")
    if changed and not raw(root, COMPAT_TESTS).startswith(
            git(root, "show", COMPAT_BASE + ":" + COMPAT_TESTS)):
        raise ValueError("Retain the original transport tests and append compatibility coverage")
    covered[head] = COMPAT_ADDITIONAL if changed else set()
    return main, head, issued, released, active, covered


def tenant_inventory_present(root):
    return any(os.path.lexists(root / name) for name in INVENTORY_PINS)


def tenant_inventory_task(root):
    checker = (root / WRAPPER).read_bytes()
    if _author_current_preimage(checker) == checker:
        raise ValueError("Active inventory checker required")
    if not author_exact_files(root, INVENTORY_PINS):
        raise ValueError("Tenant inventory contract or tests differ")
    task = json.loads((root / INVENTORY_TASK).read_bytes())
    if (task["task_id"], task["base_commit"], task["branch"], set(task["allowed_paths"])) != (
            REPORT_DOCS_ISSUE, TENANT_ISSUED, INVENTORY_BRANCH, INVENTORY_PACKET):
        raise ValueError("Unexpected inventory correction scope")
    return task


def tenant_static_regression(root, tenant):
    """A single manifest entry. No selectable task, branch or wildcard access."""
    if not author_exact_files(root, {TENANT_REGRESSION: TENANT_FROZEN[TENANT_REGRESSION]}):
        raise ValueError("Static tenant regression differs")
    entry = dict(tenant, task_id=TENANT_INVENTORY, branch="", allowed_paths=[TENANT_REGRESSION])
    return entry, frozenset({TENANT_REGRESSION})


def tenant_direct_present(root):
    return any(os.path.lexists(root / name) for name in (*TENANT_PINS, TENANT_REGRESSION))


def tenant_direct_task(root):
    author_task(root)
    if not author_exact_files(root, TENANT_PINS):
        raise ValueError("Tenant agent task or regression differs")
    task = json.loads((root / TENANT_TASK).read_bytes())
    if (task["task_id"], task["base_commit"], task["branch"], set(task["allowed_paths"])) != (
            REPORT_DOCS_ISSUE, TENANT_BASE, TENANT_PRODUCT, TENANT_FILES):
        raise ValueError("Unexpected tenant agent scope")
    return task


def tenant_predecessors(root, reader, meta):
    git, ref = meta["git"], meta["ref"]
    return (
        reader["parents"](root, git, INDEX_RELEASE) == [INDEX_BASE, INDEX_HEAD]
        and ref(root, INDEX_RELEASE + "^{tree}") == INDEX_TREE
        and author_exact_entries(root, git, INDEX_RELEASE, INDEX_PINS | {
            WRAPPER: INDEX_WRAPPER, AUTHOR_HELPER: INDEX_HELPER})
        and reader["parents"](root, git, TENANT_BASE) == [INDEX_RELEASE, TENANT_BASE_HEAD]
        and ref(root, TENANT_BASE + "^{tree}") == TENANT_BASE_TREE
        and author_exact_entries(root, git, TENANT_BASE, author_tool_pins(True))
    )


def tenant_registration_matches(root, reader, meta, raw, revision, correcting):
    if not correcting:
        # Retain the original PR226 witnesses. A copy of the new checker on
        # real PR227 cannot fall back to that path by deleting the correction.
        return revision != TENANT_ISSUED and meta["matches_commit"](root, TENANT_PACKET, revision, raw)
    git = meta["git"]
    return (
        revision == TENANT_ISSUED
        and reader["parents"](root, git, revision) == [TENANT_BASE, TENANT_ISSUED_HEAD]
        and meta["ref"](root, revision + "^{tree}") == TENANT_ISSUED_TREE
        and author_exact_entries(root, git, revision, TENANT_PINS | {
            WRAPPER: TENANT_ISSUED_WRAPPER, AUTHOR_HELPER: TENANT_ISSUED_HELPER})
    )


def tenant_transition(root, reader, meta, raw, main, head, compat=None):
    """Only the ordinary inventory correction can reissue the frozen product."""
    git, delta = meta["git"], meta["changed"]
    correcting = tenant_inventory_present(root)
    if correcting:
        tenant_inventory_task(root)
    issued = product_base = released = active = None
    previous = TENANT_BASE
    covered = {}
    watched = TENANT_PACKET | TENANT_FILES | INVENTORY_PACKET
    for revision in git(root, "rev-list", "--first-parent", "--reverse", TENANT_BASE + ".." + main).decode().split():
        parents = reader["parents"](root, git, revision)
        changes = delta(root, previous, revision)
        if not parents or parents[0] != previous:
            raise ValueError("Invalid tenant report release ancestry")
        if changes & watched:
            if (previous == TENANT_BASE and changes == TENANT_PACKET
                    and meta["owner_merge"](root, revision, TENANT_ISSUER, changes)
                    and tenant_registration_matches(root, reader, meta, raw, revision, correcting)):
                issued = revision
                if not correcting:
                    product_base = issued
            elif (correcting and previous == issued and changes == INVENTORY_PACKET
                  and meta["owner_merge"](root, revision, INVENTORY_BRANCH, changes)
                  and (revision == INVENTORY_RELEASE if compat else
                       meta["matches_commit"](root, changes, revision, raw))):
                product_base = revision
            elif (previous == product_base and changes == TENANT_FILES
                  and meta["owner_merge"](root, revision, TENANT_PRODUCT, changes)
                  and (revision == COMPAT_BASE if compat else
                       meta["matches_commit"](root, changes, revision, raw))):
                released = revision
            elif compat and released == COMPAT_BASE and revision in compat[2:4]:
                # Only these two ordinary successors have been proved above.
                pass
            else:
                raise ValueError("Unexpected tenant report transition")
        if released:
            covered[revision] = TENANT_EXISTING
            if len(parents) == 2 and meta["ref"](root, revision + "^{tree}") == meta["ref"](root, parents[1] + "^{tree}"):
                covered[parents[1]] = TENANT_EXISTING
        previous = revision

    if compat:
        if released != COMPAT_BASE:
            raise ValueError("Missing exact tenant predecessor")
        active = compat[4]
    elif correcting and not product_base:
        if main != issued or not docs_checkout_candidate(
                root, reader, meta, raw, main, INVENTORY_BRANCH, INVENTORY_PACKET):
            raise ValueError("Inventory correction requires its exact PR227 child")
        active = INVENTORY_BRANCH
    elif not issued:
        if main != TENANT_BASE or not docs_checkout_candidate(
                root, reader, meta, raw, main, TENANT_ISSUER, TENANT_PACKET):
            raise ValueError("Tenant report registration requires exact PR226")
        active = TENANT_ISSUER
    elif delta(root, main, head) & watched:
        if released or main != product_base or not docs_checkout_candidate(
                root, reader, meta, raw, main, TENANT_PRODUCT, TENANT_FILES):
            raise ValueError("Only the issued tenant agent successor is eligible")
        active = TENANT_PRODUCT

    implemented = bool(released or active == TENANT_PRODUCT)
    amended = compat and (compat[3] or active == COMPAT_PRODUCT)
    if implemented and correcting and not amended and not author_exact_files(root, TENANT_FROZEN):
        raise ValueError("The four reviewed tenant agent files must remain unchanged")
    required = TENANT_FILES if implemented else TENANT_EXISTING
    if (any(not safe(root, name) or (root / name).stat().st_mode & 0o111 for name in required)
            or not meta["matches_commit"](root, required, head, raw)
            or not implemented and (os.path.lexists(root / TENANT_REGRESSION)
                                    or not meta["matches_commit"](root, required, TENANT_BASE, raw))):
        raise ValueError("Unsafe tenant report product or predecessor")
    covered[head] = TENANT_EXISTING if implemented else frozenset()
    return main, head, product_base, released, active, covered


_tenant_previous_inputs = _li


def _li(root, modules):
    # Project only individually verified successors to their historical entries.
    reader, meta = _tenant_previous_inputs(root, modules)
    state = author_state(root)
    direct = state[4] if state else None
    if not direct or not (direct[3] or direct[4] == TENANT_PRODUCT):
        return reader, meta
    compat = state[5]
    if compat and (compat[3] or compat[4] == COMPAT_PRODUCT):
        # Restore the model adapter and its transport tests for earlier proofs.
        # The three tenant runtime entries already have their own projection below.
        reader, meta, _ = download_previous_view(
            root, reader, meta, lambda directory, path: (directory / path).read_bytes(),
            base=COMPAT_BASE, state=lambda _: compat)
    return download_previous_view(root, reader, meta, lambda directory, path: (directory / path).read_bytes(),
                                  base=TENANT_BASE, state=lambda _: direct)[:2]



_author_current_preimage = maintenance_preimage


def author_previous_wrapper(data):
    """Recover only the two pinned PR222 declarations."""
    if _sh(data) == AUTHOR_OLD_WRAPPER:
        return data
    expected = ((b"_author_seal", _author_seal, AUTHOR_OLD_SEAL),
                (b"_author_pin", _author_pin, AUTHOR_OLD_HELPER))
    for name, current, previous in expected:
        row = name + b' = "' + current.encode() + b'"'
        if data.count(row) != 1:
            raise ValueError("Maintenance correction declaration differs")
        data = data.replace(row, name + b' = "' + previous.encode() + b'"', 1)
    if _sh(data) != AUTHOR_OLD_WRAPPER:
        raise ValueError("Maintenance correction predecessor differs")
    return data


def maintenance_preimage(data):
    if _sh(data) in (AUTHOR_OLD_WRAPPER, AUTHOR_CORRECTION_WRAPPER, INDEX_WRAPPER, TENANT_ISSUED_WRAPPER,
                      INVENTORY_WRAPPER):
        before = data.partition(b"\n# MAINTENANCE-AUTHORING\n")[0]
        restored = before.replace(b" = _nw =", b" =", 1).replace(b"_nw", b"INVITATION_READBACK_WRAPPER")
        if _sh(restored) != "39e05ad8e0c0a7b9b4b19bf1e23424c067f17b8a3f2763bca29db30fb02fd287":
            raise ValueError("Maintenance predecessor differs")
        return restored
    return _author_current_preimage(data)


def author_exact_files(root, pins):
    return all(
        safe(root, path) and not (root / path).stat().st_mode & 0o111
        and _sh((root / path).read_bytes()) == digest
        for path, digest in pins.items()
    )


def author_correction_present(root):
    return any(os.path.lexists(root / path) for path in AUTHOR_CORRECTION_PINS)


def author_correction_task(root):
    if not author_exact_files(root, AUTHOR_CORRECTION_PINS):
        raise ValueError("Maintenance correction contract or fixture differs")
    wrapper = (root / WRAPPER).read_bytes()
    if author_previous_wrapper(wrapper) == wrapper:
        raise ValueError("Maintenance correction wrapper is missing")
    return json.loads((root / AUTHOR_CORRECTION_TASK).read_bytes())



def author_indexing_present(root):
    return any(os.path.lexists(root / path) for path in INDEX_PINS)


def author_indexing_task(root):
    if not author_exact_files(root, INDEX_PINS):
        raise ValueError("Maintenance indexing contract or fixture differs")
    task = json.loads((root / INDEX_TASK).read_bytes())
    if (task["task_id"], task["base_commit"], task["branch"], set(task["allowed_paths"])) != (
            REPORT_DOCS_ISSUE, INDEX_BASE, INDEX_PRODUCT, INDEX_PRODUCT_PINS.keys()):
        raise ValueError("Maintenance indexing scope differs")
    return task


def author_tool_pins(indexed):
    return AUTHOR_FROZEN_FILES | (INDEX_PRODUCT_PINS if indexed else {})


def author_static_inventory(root):
    folder = root / "apps/foundry_maintenance_author"
    if not os.path.lexists(folder):
        return False
    expected_dirs = {folder, folder / "tests"}
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Maintenance static inventory requires six exact regular files")
    if not author_exact_files(root, AUTHOR_FROZEN_FILES):
        if not author_indexing_present(root) or not author_exact_files(root, author_tool_pins(True)):
            raise ValueError("Maintenance static inventory requires six exact regular files")
        author_indexing_task(root)
    contents = set(folder.rglob("*"))
    expected = {root / name for name in AUTHOR_PATHS} | (expected_dirs - {folder})
    if contents != expected or any(path.is_symlink() for path in contents):
        raise ValueError("Maintenance static inventory contains unexpected entries")
    return True


_author_previous_stage = stage_authorities
_author_previous_branch = issued_v7_branch
_author_previous_label_state = label_state


def author_present(root):
    return any(os.path.lexists(root / path) for path in AUTHOR_PACKET - {WRAPPER})


def author_task(root):
    paths = AUTHOR_PACKET
    if any(not safe(root, path) or (root / path).stat().st_mode & 0o111 for path in paths):
        raise ValueError("Unsafe maintenance authoring registration")
    pins = dict(AUTHOR_PINS, **{AUTHOR_HELPER: _author_pin})
    if any(_sh((root / path).read_bytes()) != expected for path, expected in pins.items()):
        raise ValueError("Maintenance authoring registration bytes differ")
    checker = (root / WRAPPER).read_bytes()
    if maintenance_preimage(checker) == checker:
        raise ValueError("Maintenance authoring registration hook missing")
    return json.loads((root / AUTHOR_TASK).read_bytes())


def author_readers(root):
    import runpy

    for path, checksum in ((INVITATION_READBACK_HELPER, INVITATION_READBACK_HELPER_SHA),
                           (METADATA_SCOPE_HELPER, INVITATION_READBACK_METADATA_SHA)):
        if not safe(root, path) or _sh((root / path).read_bytes()) != checksum:
            raise ValueError("Maintenance authoring checkout reader differs")
    return runpy.run_path(root / INVITATION_READBACK_HELPER), runpy.run_path(root / METADATA_SCOPE_HELPER)


def author_state(root):
    if not author_present(root) or not os.path.lexists(root / ".git"):
        return None
    return historical_fixture_proof(root, "maintenance-authoring-scope", lambda: author_physical(root))


def author_physical(root):
    author_task(root)
    corrected = author_correction_present(root)
    if corrected:
        author_correction_task(root)
    indexing = author_indexing_present(root)
    if indexing:
        author_indexing_task(root)
    label_task(root)
    reader, meta = author_readers(root)
    reader["require_checkout"](root, meta)
    git, ref, delta = (meta[key] for key in ("git", "ref", "changed"))
    main, head = ref(root, meta["MAIN"]), ref(root, "HEAD")
    raw = lambda directory, path: (directory / path).read_bytes()
    direct = None
    inventory = tenant_inventory_present(root)
    compat = None
    if compatibility_present(root):
        if not inventory:
            raise ValueError("Compatibility registration requires the released inventory")
        compat = compatibility_transition(root, reader, meta, raw, main, head)
    if inventory and not tenant_direct_present(root):
        raise ValueError("Tenant inventory requires its original registration")
    if tenant_direct_present(root):
        tenant_direct_task(root)
        if (not indexing or not meta["ancestor"](root, TENANT_BASE, main)
                or not tenant_predecessors(root, reader, meta)):
            raise ValueError("Tenant connection requires the protected PR225 and PR226 releases")
        direct = tenant_transition(root, reader, meta, raw, main, head, compat)
    frozen_label = LABEL_PACKET | LABEL_WEB.keys()
    existing = AUTHOR_PACKET | frozen_label
    if corrected:
        existing |= AUTHOR_CORRECTION_PATHS
    if indexing:
        existing |= INDEX_PACKET
        if not corrected or not meta["ancestor"](root, INDEX_BASE, main):
            raise ValueError("Maintenance indexing requires the actual PR224 release")
    if direct:
        existing |= TENANT_PACKET
    if inventory:
        existing |= INVENTORY_PACKET
    if compat:
        existing |= COMPAT_PACKET
    if (not meta["ancestor"](root, AUTHOR_BASE, main)
            or not meta["ancestor"](root, main, head)
            or git(root, "status", "--porcelain", "--untracked-files=all", "-z")
            or any(not safe(root, path) or (root / path).stat().st_mode & 0o111
                   for path in LABEL_WEB)
            or not meta["matches_commit"](root, existing, head, raw)
            or any(_sh(raw(root, path)) != checksum for path, checksum in LABEL_WEB.items())):
        raise ValueError("Maintenance authoring requires the exact clean protected checkout")

    # These immutable releases are the exact already-verified ordinary merges on
    # the actual base. An unproved future change gets no new historical projection.
    label_overlay = {WRAPPER} | LABEL_WEB.keys()
    covered = {
        AUTHOR_LABEL_ISSUER: {WRAPPER},
        AUTHOR_LABEL_ISSUER_HEAD: {WRAPPER},
        AUTHOR_BASE: label_overlay,
        AUTHOR_LABEL_PRODUCT_HEAD: label_overlay,
    }
    previous = AUTHOR_BASE
    registered = correction = product = index_issuer = index_product = active = None
    watched = existing | AUTHOR_PATHS
    for revision in git(root, "rev-list", "--first-parent", "--reverse", AUTHOR_BASE + ".." + main).decode().split():
        parents = reader["parents"](root, git, revision)
        changed = delta(root, previous, revision)
        if not parents or parents[0] != previous:
            raise ValueError("Unexpected maintenance authoring first-parent chain")
        if changed & watched:
            if (previous == AUTHOR_BASE and changed == AUTHOR_PACKET
                    and meta["owner_merge"](root, revision, AUTHOR_ISSUER, changed)
                    and (author_original_release(root, reader, meta, revision) if corrected
                         else meta["matches_commit"](root, changed, revision, raw))):
                registered = revision
            elif (corrected and previous == registered == AUTHOR_CORRECTION_BASE
                  and changed == AUTHOR_CORRECTION_PATHS
                  and meta["owner_merge"](root, revision, AUTHOR_CORRECTION_BRANCH, changed)
                  and (author_correction_release(root, reader, meta, revision) if indexing
                       else meta["matches_commit"](root, changed, revision, raw))):
                correction = revision
            elif (registered and previous == (correction if corrected else registered)
                  and changed == AUTHOR_PATHS and meta["owner_merge"](root, revision, AUTHOR_PRODUCT, changed)
                  and (author_indexing_base(root, reader, meta, revision) if indexing
                       else meta["matches_commit"](root, changed, revision, raw)
                       and (not corrected or author_exact_files(root, AUTHOR_FROZEN_FILES)))):
                product = revision
            elif (indexing and previous == product == INDEX_BASE and changed == INDEX_PACKET
                  and meta["owner_merge"](root, revision, INDEX_ISSUER, changed)
                  and (revision == INDEX_RELEASE if direct else meta["matches_commit"](root, changed, revision, raw))):
                index_issuer = revision
            elif (index_issuer and previous == index_issuer and changed == INDEX_PRODUCT_PINS.keys()
                  and meta["owner_merge"](root, revision, INDEX_PRODUCT, changed)
                  and author_exact_entries(root, git, revision, author_tool_pins(True))):
                if direct and revision != TENANT_BASE:
                    raise ValueError("Tenant connection predecessor differs")
                index_product = revision
            elif (direct and previous == index_product and changed == TENANT_PACKET
                  and revision == (TENANT_ISSUED if inventory else direct[2])):
                active = None
            elif (inventory and previous == TENANT_ISSUED and revision == direct[2]
                  and changed == INVENTORY_PACKET):
                # tenant_transition verified both ordinary merges, including their exact entries.
                active = None
            elif compat and previous == COMPAT_BASE and revision == compat[2] and changed == COMPAT_PACKET:
                # The release includes both sealed checker files.
                active = None
            else:
                raise ValueError("Unexpected maintenance authoring release transition")
        covered[revision] = label_overlay
        if len(parents) == 2 and ref(root, revision + "^{tree}") == ref(root, parents[1] + "^{tree}"):
            covered[parents[1]] = label_overlay
        previous = revision

    if main == AUTHOR_BASE and docs_checkout_candidate(root, reader, meta, raw, main, AUTHOR_ISSUER, AUTHOR_PACKET):
        active = AUTHOR_ISSUER
    elif not registered:
        raise ValueError("Maintenance authoring registration requires the actual ordinary first merge")
    elif (corrected and main == registered == AUTHOR_CORRECTION_BASE
          and docs_checkout_candidate(root, reader, meta, raw, main, AUTHOR_CORRECTION_BRANCH, AUTHOR_CORRECTION_PATHS)):
        active = AUTHOR_CORRECTION_BRANCH
    elif (indexing and main == INDEX_BASE
          and docs_checkout_candidate(root, reader, meta, raw, main, INDEX_ISSUER, INDEX_PACKET)):
        active = INDEX_ISSUER
    elif (index_issuer and main == index_issuer and docs_checkout_candidate(
            root, reader, meta, raw, main, INDEX_PRODUCT, frozenset(INDEX_PRODUCT_PINS))):
        active = INDEX_PRODUCT
    elif direct and direct[4]:
        active = direct[4]
    elif delta(root, main, head) & watched:
        if (main != (correction if corrected else registered)
                or not docs_checkout_candidate(root, reader, meta, raw, main, AUTHOR_PRODUCT, AUTHOR_PATHS)
                or (corrected and not author_exact_files(root, AUTHOR_FROZEN_FILES))):
            raise ValueError("Only the six issued maintenance authoring paths are eligible")
        active = AUTHOR_PRODUCT
    if corrected and not correction and active != AUTHOR_CORRECTION_BRANCH:
        raise ValueError("Maintenance correction requires the exact ordinary merge or its issued branch")
    if indexing:
        if not index_issuer and active != INDEX_ISSUER:
            raise ValueError("Maintenance indexing requires its exact ordinary issuance or registration candidate")
        if not author_exact_files(root, author_tool_pins(bool(index_product or active == INDEX_PRODUCT))):
            raise ValueError("Maintenance indexing tool bytes differ")
    if (product or active == AUTHOR_PRODUCT) and any(
            not safe(root, path) or (root / path).stat().st_mode & 0o111 for path in AUTHOR_PATHS):
        raise ValueError("Maintenance authoring files require regular non-executable sources")
    covered[head] = label_overlay
    label = main, head, AUTHOR_LABEL_ISSUER, AUTHOR_BASE, None, covered
    return correction if corrected else registered, active, label, index_issuer, direct, compat


def author_exact_entries(root, git, revision, pins):
    return all(
        git(root, "ls-tree", revision, "--", path).startswith(b"100644 ")
        and _sh(git(root, "show", revision + ":" + path)) == digest
        for path, digest in pins.items()
    )


def author_correction_release(root, reader, meta, revision):
    pins = AUTHOR_CORRECTION_PINS | {WRAPPER: AUTHOR_CORRECTION_WRAPPER, AUTHOR_HELPER: AUTHOR_CORRECTION_HELPER}
    return (
        revision == AUTHOR_CORRECTION_RELEASE
        and reader["parents"](root, meta["git"], revision) == [AUTHOR_CORRECTION_BASE, AUTHOR_CORRECTION_RELEASE_HEAD]
        and meta["ref"](root, revision + "^{tree}") == AUTHOR_CORRECTION_RELEASE_TREE
        and author_exact_entries(root, meta["git"], revision, pins)
    )


def author_indexing_base(root, reader, meta, revision):
    return (
        revision == INDEX_BASE
        and reader["parents"](root, meta["git"], revision) == [AUTHOR_CORRECTION_RELEASE, INDEX_BASE_HEAD]
        and meta["ref"](root, revision + "^{tree}") == INDEX_BASE_TREE
        and author_exact_entries(root, meta["git"], revision, AUTHOR_FROZEN_FILES)
    )


def author_original_release(root, reader, meta, revision):
    """Check the immutable issuance, including both replaced historical sources."""
    git = meta["git"]
    if (revision != AUTHOR_CORRECTION_BASE
            or reader["parents"](root, git, revision) != [AUTHOR_BASE, AUTHOR_CORRECTION_HEAD]
            or meta["ref"](root, revision + "^{tree}") != AUTHOR_CORRECTION_TREE):
        return False
    originals = AUTHOR_PINS | {WRAPPER: AUTHOR_OLD_WRAPPER, AUTHOR_HELPER: AUTHOR_OLD_HELPER}
    return author_exact_entries(root, git, revision, originals)


def label_state(root):
    if not author_present(root):
        return _author_previous_label_state(root)
    proof = author_state(root)
    return proof[2] if proof else _author_previous_label_state(root)


def issued_v7_branch(branch):
    return branch in {
        AUTHOR_ISSUER, AUTHOR_PRODUCT, AUTHOR_CORRECTION_BRANCH, INDEX_ISSUER, INDEX_PRODUCT,
        TENANT_ISSUER, TENANT_PRODUCT, INVENTORY_BRANCH, COMPAT_ISSUER, COMPAT_PRODUCT,
    } or _author_previous_branch(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    scopes = {
        COMPAT_ISSUER: COMPAT_PACKET, COMPAT_PRODUCT: COMPAT_FILES,
        TENANT_ISSUER: TENANT_PACKET, TENANT_PRODUCT: TENANT_FILES, INVENTORY_BRANCH: INVENTORY_PACKET,
        AUTHOR_ISSUER: AUTHOR_PACKET, AUTHOR_CORRECTION_BRANCH: AUTHOR_CORRECTION_PATHS,
        AUTHOR_PRODUCT: AUTHOR_PATHS, INDEX_ISSUER: INDEX_PACKET, INDEX_PRODUCT: frozenset(INDEX_PRODUCT_PINS),
    }
    selected = branch in scopes
    try:
        state = author_state(root)
        physical = os.path.lexists(root / ".git")
        if (identity in (AUTHOR_INVENTORY, TENANT_INVENTORY) or not physical
                and (selected or (paths or set()) & (AUTHOR_PATHS | set(AUTHOR_CORRECTION_PINS)
                                               | INDEX_PINS.keys() | TENANT_PINS.keys()
                                               | INVENTORY_PINS.keys() | COMPAT_PINS.keys() | {TENANT_REGRESSION}))):
            raise ValueError("Maintenance inventory is not task authority")
        if selected and (not state or identity != REPORT_DOCS_ISSUE or state[1] != branch or paths != scopes[branch]):
            raise ValueError("Unissued maintenance authoring scope")
        authorities, faults = _author_previous_stage(
            root, catalog, schema_errors, task_errors, identity,
            None if selected else branch, None if selected else paths,
        )
        if not author_present(root):
            return authorities, faults
        task = author_task(root)
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
                or (task["task_id"], task["base_commit"], task["branch"], set(task["allowed_paths"]))
                != (REPORT_DOCS_ISSUE, AUTHOR_BASE, AUTHOR_PRODUCT, AUTHOR_PATHS)):
            raise ValueError("Maintenance authoring contract differs")
        issuer = dict(task, branch=AUTHOR_ISSUER, execution_id=task["execution_id"] + "-ISSUANCE",
                      allowed_paths=sorted(AUTHOR_PACKET), restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"])
        authorities += ((issuer, frozenset(AUTHOR_PACKET)),)
        indexing = author_indexing_task(root) if author_indexing_present(root) else None
        if indexing and (schema_errors(schema, indexing) or task_errors(indexing, catalog, source) or not ready(indexing)):
            raise ValueError("Maintenance indexing contract is invalid")
        tenant = tenant_direct_task(root) if tenant_direct_present(root) else None
        if tenant and (not indexing or schema_errors(schema, tenant)
                       or task_errors(tenant, catalog, source) or not ready(tenant)):
            raise ValueError("Invalid tenant agent registration")
        amendment = tenant_inventory_task(root) if tenant_inventory_present(root) else None
        if amendment and (not tenant or schema_errors(schema, amendment)
                          or task_errors(amendment, catalog, source) or not ready(amendment)):
            raise ValueError("Invalid tenant inventory correction")
        compat_task = compatibility_task(root) if compatibility_present(root) else None
        if compat_task and (not amendment or schema_errors(schema, compat_task)
                            or task_errors(compat_task, catalog, source) or not ready(compat_task)):
            raise ValueError("Invalid v4 compatibility registration")
        corrected = author_correction_present(root)
        if corrected:
            correction = author_correction_task(root)
            if (schema_errors(schema, correction) or task_errors(correction, catalog, source)
                    or not ready(correction)
                    or (correction["task_id"], correction["base_commit"], correction["branch"],
                        set(correction["allowed_paths"])) != (REPORT_DOCS_ISSUE, AUTHOR_CORRECTION_BASE,
                        AUTHOR_CORRECTION_BRANCH, AUTHOR_CORRECTION_PATHS)):
                raise ValueError("Maintenance fixture correction scope differs")
            if physical:
                authorities += ((correction, AUTHOR_CORRECTION_PATHS),)
            else:
                # Whole-tree scanning still checks every file. This entry never
                # advertises a real task identity or selectable branch.
                inventory_paths = AUTHOR_CORRECTION_PATHS | (INDEX_PACKET if indexing else set())
                if tenant:
                    inventory_paths |= TENANT_PACKET
                if compat_task:
                    # Even a changed transport cannot make the original tenant
                    # regression optional in a checkout without release history.
                    if not author_exact_files(root, {name: TENANT_FROZEN[name]
                                                     for name in TENANT_FILES - COMPAT_FILES}):
                        raise ValueError("Compatibility inventory requires the frozen tenant entries")
                    inventory_paths |= COMPAT_PACKET
                if amendment:
                    inventory_paths |= INVENTORY_PACKET
                    if os.path.lexists(root / TENANT_REGRESSION):
                        authorities += (tenant_static_regression(root, tenant),)
                    elif author_exact_files(root, {name: TENANT_FROZEN[name] for name in TENANT_EXISTING}):
                        raise ValueError("Frozen tenant application requires its regression")
                if author_static_inventory(root):
                    inventory_paths |= AUTHOR_PATHS
                inventory = dict(correction, task_id=AUTHOR_INVENTORY, branch="",
                                 allowed_paths=sorted(inventory_paths),
                                 restricted_paths=task["restricted_paths"])
                authorities += ((inventory, inventory_paths),)
        if state and state[0]:
            authorities += ((dict(task, base_commit=state[0]), AUTHOR_PATHS),)
        if state and indexing:
            index_issuer = dict(indexing, branch=INDEX_ISSUER, execution_id=indexing["execution_id"] + "-ISSUANCE",
                                allowed_paths=sorted(INDEX_PACKET), restricted_paths=issuer["restricted_paths"])
            authorities += ((index_issuer, INDEX_PACKET),)
            if state[3]:
                authorities += ((dict(indexing, base_commit=state[3]), scopes[INDEX_PRODUCT]),)
        if state and tenant:
            registration = dict(tenant, branch=TENANT_ISSUER, execution_id=tenant["execution_id"] + "-ISSUANCE",
                                allowed_paths=sorted(TENANT_PACKET), restricted_paths=issuer["restricted_paths"])
            authorities += ((registration, TENANT_PACKET),)
            if amendment:
                authorities += ((amendment, INVENTORY_PACKET),)
            direct = state[4]
            if direct[2]:
                authorities += ((dict(tenant, base_commit=direct[2]), TENANT_FILES),)
        if state and compat_task:
            registration = dict(compat_task, branch=COMPAT_ISSUER,
                                execution_id=compat_task["execution_id"] + "-ISSUANCE",
                                allowed_paths=sorted(COMPAT_PACKET), restricted_paths=issuer["restricted_paths"])
            authorities += ((registration, COMPAT_PACKET),)
            if state[5][2]:
                authorities += ((dict(compat_task, base_commit=state[5][2]), COMPAT_FILES),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["Maintenance authoring scope denied: " + str(error)]


# APBRA-160. One documentation successor after the ordinary PR231 release.
GUIDE_BASE = "b54a61d584dc8af884f793715ab7285359a89dcf"
GUIDE_TREE = "8339fb9567cb89f060ea9ab0d8eee5b1bbb47a56"
GUIDE_PARENTS = ["8d9ee78082f55af11b5d7dadb056a78b573fab65", "71758b7a5f08143b5171c1e1bf9842fa6e593c9f"]
GUIDE_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-documentation-issuance-v2"
GUIDE_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-report-documentation"
GUIDE_TASK = "tasks/APBRA-160-report-documentation-20261223.json"
GUIDE_PINS = {'tasks/APBRA-160-report-documentation-20261223.json': 'e051243d2a63f12dd271bbf70861807f5f5a6fb1c1bc5d1f41bcd8372167936f', 'tests/bootstrap/test_report_documentation_successor_scope.py': 'bc195fce7a94f0eca70978e052eb739309b353098205cce0ce1b01976df608f2'}
GUIDE_PACKET = frozenset(GUIDE_PINS) | {WRAPPER, AUTHOR_HELPER}
GUIDE_TEXT = {
    "AGENTS.md": 'd97cd9f4f705d7fe08bb466841b67932da6fa9737b8f26314cb7dd5a2e317a6e',
    "AI-RAG-SPEC.md": 'b1de2109edd4ba4831bc787e6450480aa262377617e3ba58c66269554f226e91',
    "ARCHITECTURE.md": 'a38359d7e42b31a0a44a689ba26d312b5f88883b5bddd05e6f265fe852d4e358',
    "DATA-MODEL.md": 'e2bd9eaafefb2f631c57d3bcbe93e7a140f70761bc7875bff7b02e591dda3d72',
    "MVP-ACCEPTANCE-CRITERIA.md": 'b81fc408c5b7e082d999a6afb067366bf72f558da10ef459423ef76d254266be',
    "POWERBI-GENERATION-SPEC.md": '0815783242fb74fb85fa062ecda1000c2d17e581b0b877209abdbc8900901997',
    "README.md": '8d34ca694a786af44e69117fcaef80ad26f91335bd34247d6e1268c4c684cf22',
    "REQUIREMENTS.md": '64d0d2eb81247bd00c728ddc1f1055edcc7101ee2cd7cb9b1960d8801982a70f',
    "SECURITY.md": '5fe9737b005e03a50b45d4e9a8c533dc4bedc1f1a0239601aec5d0810b0f180b',
    "apps/api/README.md": 'ab346f370583ae912540aa83f01a0fc987d4431e6aa001fcf3a8ac5bcd5ad15b',
    "apps/web/README.md": 'a846e521d0569eb1ae9377068279ddc442beaa6203f89758be1e54a0d6991af6',
    "docs/decisions/foundry-v10-report-transport.md": '1f31fed585a37ac0151d7a99a386a1ccf252f335ed1ac98f5ec1686c524b8fda',
    "docs/decisions/foundry-v7-qualification.md": 'e4f940052495e322f231ce2b8c71b29f896a06c68325f2843424508c879161ea',
    "docs/decisions/implementation-baseline.md": '452d3ae0bad498a61eda64a3128c2df8b03c836740a3f6bdb15c8cdab1f3631f',
    "docs/decisions/solo-owner-process.md": '2f54928cb37329a7a7441c10abdd3ad103c8b1afe497f24473fcee5f76c48c6f',
    "docs/engineering/APBRA-27-build-contract.md": 'ffd26c753413e17592b73d564f56c7e35f5be2ccb341a8a7d52b679bb7050600',
    "docs/engineering/bootstrap-evidence.md": 'f6f5bc7abebe4111663bbc0d3693e7f1439f0636c2e097769e586569946e47fa',
    "docs/engineering/capstone-evidence.md": None,
    "docs/engineering/codex-handoff.md": '6802011b2663f8ca016721fda404e45645900bcf72379118f477d02061281b71',
    "docs/engineering/public-repository-review.md": 'f66ffac8c98a891dd613fa5713243cd8a2ca1d4e2429a3f0719ddc1c5d1c55df',
    "docs/engineering/repository-controls.md": '489211f09475dc40dc33c0fc916e59aed2ac4d73c7f9874e397a47d6f2fcbabc',
    "docs/engineering/review-20260916.md": 'ef12d093ad56601381cac8790f52d1f41f29090f55dbab82fe5ea1ab5cfe067a',
    "tests/bootstrap/evaluation/README.md": 'df019e8bfe0a5a6ad4102c9569c772624b4d5411875a722762ef9f05a3ad7061',
}
GUIDE_PATHS = frozenset(GUIDE_TEXT)
GUIDE_REMOVED = "docs/engineering/capstone-evidence.md"
# Only the actual PR233 merge can authorise the separate historical correction.
GUIDE_RELEASE = "f5beefad944467b494b101844fdfd5f20af6c629"
GUIDE_CORRECTION = "agent/APBRA-DEVOPS/APBRA-160-report-documentation-history"
GUIDE_HISTORY = {
    "scripts/check_ci_browser_registration_v3.py": "fb8d8bf7c61fde0d74cfe45d5f873f30bac35e614ccd7995f3b3372e19560602",
    "tests/bootstrap/test_generation_scope.py": "3b40cc5d563af7ab68d0b15907e4ee5eaa5d81bb9135f4305b0e5a3d0d4c7626",
    "tests/bootstrap/test_historical_fixture_staging_20261012_scope.py": "d12f61c7ee27f5ed426d05c08a4f1c302f22effd6b1e0097261746eb1e512353",
    "tests/bootstrap/test_foundry_v7_scope.py": "229d01737222a6905ad85f7d224ca6441232fcc05f52e304fc2625270041d9bf",
}
GUIDE_REPAIR = frozenset(GUIDE_HISTORY) | {AUTHOR_HELPER, WRAPPER}
GUIDE_ORIGINALS = {
    GUIDE_REMOVED: "16925ddfa87352ac21d9629d69410b7edaa648ced81e189c1dade7ec805e043d",
    "docs/decisions/foundry-v7-qualification.md": "016401fadf78e113faf7aac7d0b7915188f8235256b16a85d669300a40b00602",
}
GUIDE_BASELINE = "docs/decisions/implementation-baseline.md"
GUIDE_PERMALINK = "https://github.com/haseebulhaque/apbra/blob/" + GUIDE_RELEASE + "/apps/api/src/apbra_api/foundry_v10_report_transport.py"
GUIDE_REVISED = GUIDE_TEXT | {GUIDE_BASELINE: "d3032b1dc7f6f0f715f434e846e7a2becaec9d65f0818726ef2b296b45fea6b3"}
_guide_v3_safe = v3_safe


def v3_safe(root):
    # Historical readers still require the exact original V3 or parallel helper.
    if _guide_v3_safe(root):
        return True
    if not author_exact_files(root, {V3_PATH: GUIDE_HISTORY[V3_PATH]}):
        return False
    before, marker, _ = (root / V3_PATH).read_bytes().partition(
        b"\n\n# Project just the two documentary fixture reads back to their reviewed sources.")
    return bool(marker) and _sh(before) == PARALLEL_PINS[V3_PATH]


def guide_historical_document(root, path):
    """Read one historical test input only after verifying the actual release stage."""
    expected = GUIDE_ORIGINALS[path]
    active, releases, _, meta = guide_checkout(root)
    if not releases or releases[0] != GUIDE_RELEASE:
        raise ValueError("A historical guide requires actual PR233")
    if active != GUIDE_BRANCH and len(releases) < 3 and not author_exact_files(root, {path: expected}):
        raise ValueError("Unexpected change before documentation release")
    original = meta["git"](root, "show", GUIDE_RELEASE + ":" + path)
    if _sh(original) != expected:
        raise ValueError("Historical guide differs from the original registration")
    return original


_guide_prior_stage = stage_authorities
_guide_prior_qualified = qualified_paths
_guide_prior_branch = issued_v7_branch
_guide_prior_receiver = verify_isolated_copy_receiver_fixture



# APBRA-160. One exact application successor to the ordinary PR235 tree.
SESSION_BASE = "44d4c7c393ca20e6608fe5ac04bd24ffe138d15d"
SESSION_TREE = "010d6651d8047922dcca92779f5714411548d11d"
SESSION_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-tenant-report-registration"
SESSION_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-tenant-report-session"
SESSION_TASK = "tasks/APBRA-160-tenant-report-session-20261224.json"
SESSION_PINS = {
    "tasks/APBRA-160-tenant-report-session-20261224.json": "99bf98dff8cbb8d361284ef48bb597db390b125e38e51bdb805cdf4657a546e9",
    "tests/bootstrap/test_tenant_report_session_scope.py": "c5eee454c14fde936a69024351f56ade7ac65262aba83125a67402c362e2b421"
}
SESSION_PACKET = frozenset(SESSION_PINS) | {AUTHOR_HELPER, WRAPPER}
SESSION_PRODUCT = {
    "apps/api/src/apbra_api/api.py":
        "5d14ffd9c2e0ca2d809ce5ae580cb2a6522b23f7a4f7ddb3448b078ae3458ce2",
    "apps/api/src/apbra_api/request_outputs.py":
        "eeace6290728b6b6ed682876e937663bb0caf85082cc7aced7ba2705e8801e1a",
    "apps/api/src/apbra_api/tenant_report_session.py":
        "2c7aea96bcc726f330627e14478552db5afc765f65a106b45959fa749b703682",
    "apps/api/tests/test_tenant_report_session.py":
        "ef424b161a127758c3d6a0478fa6b5186f17e31a11f488d7f4380b589c6a4e36",
    "apps/web/src/BusinessReportJourney.test.tsx":
        "51858e7c90bd689b6e394420dd17824c044c2b8c2cb32a7812cb126deb7fceee",
    "apps/web/src/BusinessReportJourney.tsx":
        "6a03e6d50b154df04de42d695911da84f0e83140647147a85e5e201fddc65b2c",
    "apps/web/src/api.ts":
        "d7bf7613f7451fc3a0f3415104b7c0dd142978d7d4c758a25acb2929d046869a",
    "apps/web/src/privateCases.test.tsx":
        "f633fc42d33b2a93fababdf4ae231c694f76343e17b34e4ee51298d97c5d1df0",
    "apps/web/src/privateCases.tsx":
        "09089cca194d39de894d49e05da0b84f4df04d3b8f0b2829f28cbfee3d4da77e"
}
SESSION_FILES = frozenset(SESSION_PRODUCT)


SESSION_ADDITIONS = frozenset({
    "apps/api/src/apbra_api/tenant_report_session.py",
    "apps/api/tests/test_tenant_report_session.py",
})
SESSION_INVENTORY = "report-session-static-inventory"
SESSION_REGISTRATION = "862998885aeeba2fc464b18087fca590a061fe45"
SESSION_CORRECTION = "agent/APBRA-DEVOPS/APBRA-160-tenant-session-inventory"
SESSION_REPAIR = frozenset({AUTHOR_HELPER, WRAPPER})


UPLOAD_BASE = "1564433f3babaea44720773e4e964f51f2f9bd76"
UPLOAD_TREE = "101d8ea612842c7bbf37033fc58e877c827c44ca"
UPLOAD_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-upload-ux-registration"
UPLOAD_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-report-upload-ux"
UPLOAD_TASK = "tasks/APBRA-160-report-upload-ux-20261231.json"
UPLOAD_PINS = {
    "tasks/APBRA-160-report-upload-ux-20261231.json": "3ceb0497aaac65404b0b2814e234e82862cfcdd1fc15d5de403623a8a619e096",
    "tests/bootstrap/test_report_upload_ux_scope.py": "17b74f983f1bab04bcba5205d100f47d4bc5dcae174e04f581a94fe7124a72e3",
}
UPLOAD_PACKET = frozenset(UPLOAD_PINS) | {AUTHOR_HELPER, WRAPPER}
UPLOAD_FILES = SESSION_ADDITIONS | {
    "apps/web/src/BusinessReportJourney.tsx",
    "apps/web/src/BusinessReportJourney.test.tsx",
    "apps/web/src/durableConversation.tsx",
    "apps/web/src/durableConversation.test.tsx",
    "apps/web/e2e/private-case.spec.ts",
}


# PR239 issued the original branch. Only its actual merge may enter the
# inventory correction. The original reissue name remains reserved.
UPLOAD_REGISTRATION = "dfb22eb6bec7b7e83123cc3032a596205753b251"
UPLOAD_CORRECTION = "agent/APBRA-DEVOPS/APBRA-160-upload-inventory-correction"
UPLOAD_REISSUE = "agent/APBRA-DEVOPS/APBRA-160-report-upload-ux-reissue"
UPLOAD_REPAIR = frozenset({AUTHOR_HELPER, WRAPPER})
UPLOAD_ORIGINAL = {
    **{name: SESSION_PRODUCT[name] for name in UPLOAD_FILES & SESSION_FILES},
    "apps/web/e2e/private-case.spec.ts":
        "274315151cd3b8ff04c74c0b52ca35dac07a03fdf09fbac39c0820168013536a",
    "apps/web/src/durableConversation.test.tsx":
        "fc47471d44b98506dadd81229b504e10143adb13c6f229dc788c37cdeb0ce9ae",
    "apps/web/src/durableConversation.tsx":
        "13261e26b7254dee9a5d9c9d10901d55855f90fbf514d0869921f4fc8d260313",
}
# Reviewed application head 2de85bf726e876c553b4c488271b578859a85a72.
UPLOAD_FROZEN = {
    "apps/api/src/apbra_api/tenant_report_session.py":
        "971c16c236b681d0a48f23ff7c9fc8fda4d62862160aeb661e755762c72796f3",
    "apps/api/tests/test_tenant_report_session.py":
        "d356da8dcabd767a6b9fe999663a92d6639ab3c1a2fff60842fe7e4abb62345a",
    "apps/web/e2e/private-case.spec.ts":
        "1375b7790e317ae7c6f3903768da429369ce1c0d385808d155826986c119caf5",
    "apps/web/src/BusinessReportJourney.test.tsx":
        "72cf853c5568a8f3bb2eaf312b74f6a0356f4bbe33afb1d511ea4429428bc7f8",
    "apps/web/src/BusinessReportJourney.tsx":
        "a6bde2f41918056f3caf8ba6510465ada8b00a3348aec4ebcde8da0ac558e1bf",
    "apps/web/src/durableConversation.test.tsx":
        "71b23247e1a5aa04592b49b04983ad25586d046312ec70dbb9c6f893077c5085",
    "apps/web/src/durableConversation.tsx":
        "6a998deb69f85330e58d3b5ed93dfb5cbe0c621075290d42dca1767bccc2b488",
}


# Only the actual PR241 merge can issue the new pair of API files. The five
# web entries stay frozen. Earlier complete sets are inventory, never substitutes.
INPUT_REGISTRATION = "21e05a0b40f13d58b480f32fb9cdd1df5f45c787"
INPUT_TREE = "8e3f8cc16c004b7baa7c595f6c39260b902acf15"
INPUT_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-input-registration"
INPUT_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-report-input-protection"
INPUT_REVIEWED = {
    **UPLOAD_FROZEN,
    "apps/api/src/apbra_api/tenant_report_session.py":
        "52673d581f62448e5a4064503bf12baa19c34ec0e57a3f1642291dd582158f27",
    "apps/api/tests/test_tenant_report_session.py":
        "68e61a6a2d32dee812cafb6038cb3e7f2c8d393f6b4d664588e77cd7ecd1b91c",
}


# The PR242 merge fixes the starting tree. Only this registration and its
# single application successor can select the corrected pair of API files.
FIELD_BASE = "43afe179ee3308fe213823218f43e578df765181"
FIELD_TREE = "855efcfc7147b316236a1907a3bf43bd13857872"
FIELD_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-field-registration"
FIELD_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-protected-report-fields"
FIELD_REVIEWED = {
    **INPUT_REVIEWED,
    "apps/api/src/apbra_api/tenant_report_session.py":
        "8c15ee353247748d58842cf5bdc4bbded72ca8113080826672dbde7a8c70c197",
    "apps/api/tests/test_tenant_report_session.py":
        "e9a1b1114833b5a77e1814c8e018c005534241bcf4e1abf18dc9f2f4d037ecac",
}


# The actual PR243 merge now leads to a documentation-only successor.
# Its proposed application stays on hold. Preserve earlier release fixtures.
REFRESH_BASE = "cf4cb4a715322c0a4dd6cc075e91e1ec71aa2f34"
REFRESH_TREE = "b5008f665bea4a0fc0d66be2ef21e75a4b263a05"
REFRESH_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-mvp-guide-registration"
REFRESH_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-mvp-guide-refresh"
REFRESH_TASK = "tasks/APBRA-160-mvp-guide-refresh-20270102.json"
REFRESH_PINS = {
    "tasks/APBRA-160-mvp-guide-refresh-20270102.json":
        "cd89a8779f7fba9921076148c4871fb8ee2c4952110c379d7e20917cab28c492",
    "tests/bootstrap/test_mvp_guide_refresh_scope.py":
        "5d55276813fa92a57d4ad7ac6b7525b77c23b4bd8e328b1e6f4d1f8edf448c2f",
}
REFRESH_PACKET = frozenset(REFRESH_PINS) | {WRAPPER, AUTHOR_HELPER}
REFRESH_TEXT = {
    "MVP-ACCEPTANCE-CRITERIA.md":
        "2d1883383d82e294eafbac8f1a5f41e4e8302214493b87e3c9667d8c9d4f2377",
    "README.md":
        "f06ecbeb816106c2ae902e904b97a77b4885077ddb320e8c5c4590653200a36e",
    "apps/api/README.md":
        "72ac1f2f833a848866d98faf1188d857722a0212dc00fe62633ab04d994116fa",
    "apps/web/README.md":
        "c65e4bab8758ca25b97eb42ae169cf3972a33c41e7b572548d3052f695088cb4",
    "docs/decisions/implementation-baseline.md":
        "20789c6ac9c9259adbc7171371e6065f324706b4ac4fe15ec9888fac46ec3071",
    "docs/engineering/codex-handoff.md":
        "1d9ba33131e896f8ce4d07ff56bfb18f9d0035f73391e9db3a21ab7435553d56",
}
REFRESH_FILES = frozenset(REFRESH_TEXT)


# PR245 closed the guide-only sequence. Only this actual base may issue
# the successor. Its registration and application are separate ordinary merges.
DESKTOP_BASE = "a924a42ec051b505a776907ff7873f2dbb463e56"
DESKTOP_TREE = "399f3d1a9699038b1dfb414d8d4de8e342464bb0"
DESKTOP_ISSUER = "agent/APBRA-DEVOPS/APBRA-160-report-desktop-inputs-registration"
DESKTOP_BRANCH = "agent/APBRA-DEVOPS/APBRA-160-report-desktop-inputs"
DESKTOP_TASK = "tasks/APBRA-160-report-desktop-inputs-20270102.json"
DESKTOP_PINS = {
    "tasks/APBRA-160-report-desktop-inputs-20270102.json":
        "9334b228f3e32578c15953059b06fd9403159e0d168cc3d6913acbaa484554fd",
    "tests/bootstrap/test_report_desktop_inputs_scope.py":
        "4cf087ff8fe5b890056d014cd7f0d7e64e7f8caa8c1172980bfcc75c34ade998",
}
DESKTOP_PACKET = frozenset(DESKTOP_PINS) | {WRAPPER, AUTHOR_HELPER}
DESKTOP_MIGRATION = "apps/api/alembic/versions/20270102_19_report_reference_documents.py"
DESKTOP_FILES = UPLOAD_FILES | {
    DESKTOP_MIGRATION,
    "apps/api/src/apbra_api/api.py",
    "apps/api/src/apbra_api/evidence.py",
    "apps/api/src/apbra_api/native_case_files.py",
    "apps/api/src/apbra_api/persistence.py",
    "apps/api/src/apbra_api/reference_material.py",
    "apps/api/src/apbra_api/tenant_settings.py",
    "apps/api/tests/test_config.py",
    "apps/api/tests/test_evidence.py",
    "apps/api/tests/test_migrations.py",
    "apps/api/tests/test_native_case_files.py",
    "apps/api/tests/test_native_organisation.py",
    "apps/api/tests/test_reference_material.py",
    "apps/api/tests/test_tenant_settings.py",
    "apps/web/src/api.ts",
}


def desktop_contract(root, catalog, schema_errors, task_errors):
    if not author_exact_files(root, DESKTOP_PINS):
        raise ValueError("Report input registration differs")
    task = json.loads((root / DESKTOP_TASK).read_bytes())
    schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
    source = json.loads((root / V10_SOURCE).read_bytes())
    if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
            or (task["task_id"], task["branch"], task["base_commit"], task["allowed_paths"])
            != (REPORT_DOCS_ISSUE, DESKTOP_BRANCH, DESKTOP_BASE, sorted(DESKTOP_FILES))):
        raise ValueError("Report input contract differs")
    return task


def desktop_product(active, releases):
    return releases[11:12] == [DESKTOP_BASE] and (active == DESKTOP_BRANCH or len(releases) == 14)


def desktop_checkout(root, meta, active, releases):
    if (meta["ref"](root, DESKTOP_BASE + "^{tree}") != DESKTOP_TREE
            or not author_exact_files(root, DESKTOP_PINS)
            or not author_exact_entries(root, meta["git"], DESKTOP_BASE, SESSION_PRODUCT)):
        raise ValueError("Wrong report input base or registration")
    if desktop_product(active, releases):
        # The full diff, Git blob bytes and regular modes are checked by
        # guide_checkout. A deleted path can also appear in that diff.
        entries = meta["git"](root, "ls-tree", "-z", "--name-only", "HEAD", "--", *sorted(DESKTOP_FILES))
        if (set(entries.decode().split("\0")[:-1]) != DESKTOP_FILES
                or any(not safe(root, name) or not (root / name).read_bytes().strip()
                       for name in DESKTOP_FILES)):
            raise ValueError("Missing or empty report input file")
    elif os.path.lexists(root / DESKTOP_MIGRATION):
        raise ValueError("Premature report input migration")


def desktop_snapshot(root, source):
    """Compare a non-authorising fixture to the actual product tree under test.

    The historical checker may be executing in a PR227 fixture with no later
    history. Use only pinned readers from this checker. The suite's checkout
    supplies Git objects, never executable code or a new task authority.
    """
    reader, meta = author_readers(Path(__file__).resolve().parents[1])
    reader["require_checkout"](source, meta)
    git, ref = meta["git"], meta["ref"]
    main, head = ref(source, meta["MAIN"]), ref(source, "HEAD")
    parents = reader["parents"](source, git, head)
    if not parents or ref(source, DESKTOP_BASE + "^{tree}") != DESKTOP_TREE:
        raise ValueError("Missing report input snapshot base")
    issued = parents[0]
    if (reader["parents"](source, git, issued)[:1] != [DESKTOP_BASE]
            or not meta["owner_merge"](source, issued, DESKTOP_ISSUER, DESKTOP_PACKET)
            or not author_exact_entries(source, git, issued, DESKTOP_PINS)
            or not author_exact_entries(source, git, issued, {AUTHOR_HELPER: _author_pin})):
        raise ValueError("Wrong report input snapshot registration")
    # The original static test clears the outer CI environment. Compare the
    # parent and child trees directly, without using the copy to issue work.
    if main == head:
        valid = meta["owner_merge"](source, head, DESKTOP_BRANCH, DESKTOP_FILES)
    elif main == issued:
        branch = git(source, "branch", "--show-current").decode().strip()
        valid = (branch == DESKTOP_BRANCH and parents == [issued]) or (
            not branch and len(parents) == 2
            and reader["parents"](source, git, parents[1]) == [issued]
            and ref(source, head + "^{tree}") == ref(source, parents[1] + "^{tree}"))
    else:
        valid = False
    if not valid or meta["changed"](source, issued, head) != DESKTOP_FILES:
        raise ValueError("Wrong report input snapshot history")
    expected = DESKTOP_PACKET | DESKTOP_FILES
    entries = git(source, "ls-tree", "-rz", head, "--", *sorted(expected))
    seen = set()
    for line in entries.split(b"\0")[:-1]:
        info, path = line.split(b"\t", 1)
        mode, kind, oid = info.split()
        name = path.decode()
        if (mode != b"100644" or kind != b"blob" or name not in expected
                or not safe(root, name) or (root / name).stat().st_mode & 0o111):
            raise ValueError("Unsafe report input snapshot")
        content = (root / name).read_bytes()
        if not content.strip() or hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest().encode() != oid:
            raise ValueError("Report input snapshot differs from Git")
        seen.add(name)
    if seen != expected:
        raise ValueError("Incomplete report input snapshot")


def desktop_inventory(task):
    # Inventory only the one new path after release, never grant an edit.
    paths = frozenset({DESKTOP_MIGRATION})
    return dict(task, task_id="report-input-inventory", branch="", allowed_paths=sorted(paths)), paths


def refresh_contract(root, catalog, schema_errors, task_errors):
    if not author_exact_files(root, REFRESH_PINS):
        raise ValueError("Guide refresh registration differs")
    task = json.loads((root / REFRESH_TASK).read_bytes())
    schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
    source = json.loads((root / V10_SOURCE).read_bytes())
    if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
            or (task["task_id"], task["branch"], task["base_commit"], task["allowed_paths"])
            != (REPORT_DOCS_ISSUE, REFRESH_BRANCH, REFRESH_BASE, sorted(REFRESH_FILES))):
        raise ValueError("Guide refresh task differs")
    return task


def upload_present(root):
    return any(os.path.lexists(root / name) for name in UPLOAD_PINS)


def upload_contract(root, catalog, schema_errors, task_errors):
    if not author_exact_files(root, UPLOAD_PINS):
        raise ValueError("Incomplete or altered upload registration")
    task = json.loads((root / UPLOAD_TASK).read_bytes())
    schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
    source = json.loads((root / V10_SOURCE).read_bytes())
    if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
            or (task["task_id"], task["branch"], task["base_commit"], task["allowed_paths"])
            != (REPORT_DOCS_ISSUE, UPLOAD_BRANCH, UPLOAD_BASE, sorted(UPLOAD_FILES))):
        raise ValueError("Report upload contract differs")
    return task


def upload_checkout(root, meta, active, releases):
    """Keep reconstructed issuances separate from the real PR239 successor."""
    git = meta["git"]
    if (releases[5:6] != [UPLOAD_BASE] or meta["ref"](root, UPLOAD_BASE + "^{tree}") != UPLOAD_TREE
            or not author_exact_entries(root, git, UPLOAD_BASE, SESSION_PRODUCT)
            or not author_exact_files(root, UPLOAD_PINS)):
        raise ValueError("Report upload requires the original PR238 and intact registration")
    # The complete tree and working modes are checked by guide_checkout.
    # A changed-path set alone would also match deletion of a required entry.
    entries = git(root, "ls-tree", "--name-only", "-z", "HEAD", "--", *sorted(UPLOAD_FILES))
    if (set(entries.decode().split("\0")[:-1]) != UPLOAD_FILES
            or any(not safe(root, name) or not (root / name).stat().st_size for name in UPLOAD_FILES)):
        raise ValueError("Report upload files must remain present and nonempty")
    if releases[6:7] == [UPLOAD_REGISTRATION]:
        if len(releases) == 7 and active != UPLOAD_CORRECTION:
            raise ValueError("Report upload requires the inventory correction")
        if len(releases) >= 8:
            if (releases[7] != INPUT_REGISTRATION
                    or meta["ref"](root, INPUT_REGISTRATION + "^{tree}") != INPUT_TREE):
                raise ValueError("Report input registration requires the original PR241 merge")
            if len(releases) == 8 and active != INPUT_ISSUER:
                raise ValueError("Report input registration is missing")
        if len(releases) >= 9:
            if (releases[8] != FIELD_BASE
                    or meta["ref"](root, FIELD_BASE + "^{tree}") != FIELD_TREE):
                raise ValueError("Report field registration requires the original PR242 merge")
            if len(releases) == 9 and active != FIELD_ISSUER:
                raise ValueError("Report field registration is missing")
        if releases[9:10] == [REFRESH_BASE]:
            # The registration updates only the two sealed helpers and adds its
            # own task and tests. All seven application files stay at PR238.
            if (meta["ref"](root, REFRESH_BASE + "^{tree}") != REFRESH_TREE
                    or not author_exact_files(root, REFRESH_PINS)
                    or not author_exact_entries(root, git, REFRESH_BASE, UPLOAD_ORIGINAL)):
                raise ValueError("Wrong guide refresh base or registration")
            if desktop_product(active, releases):
                # The old seven files remain hash-bound at their actual release.
                if not author_exact_entries(root, git, DESKTOP_BASE, UPLOAD_ORIGINAL):
                    raise ValueError("Prior seven report inputs differ")
                return
            expected = UPLOAD_ORIGINAL
        else:
            if len(releases) >= 10 and meta["changed"](root, releases[9], "HEAD") & UPLOAD_PACKET:
                raise ValueError("Protected report field registration changed")
            expected = FIELD_REVIEWED if active == FIELD_BRANCH or len(releases) == 11 else UPLOAD_ORIGINAL
        if expected.keys() != UPLOAD_FILES or not author_exact_files(root, expected):
            raise ValueError("Report upload differs from the reviewed seven files")
    elif len(releases) >= 7 and meta["changed"](root, releases[6], "HEAD") & UPLOAD_PACKET:
        raise ValueError("Report upload registration changed after release")


def session_static(root, catalog, schema_errors, task_errors, identity, branch, paths):
    """Inventory two new files in historical copies without issuing a branch."""
    if identity in (SESSION_INVENTORY, "report-input-inventory") or (
            paths and paths & (SESSION_ADDITIONS | {DESKTOP_MIGRATION})):
        raise ValueError("Static report session inventory grants no task authority")
    previous, faults = guide_static(root, catalog, schema_errors, task_errors, identity, branch, paths)
    if faults or (not upload_present(root)
                  and not any(os.path.lexists(root / name) for name in SESSION_ADDITIONS)):
        return previous, faults
    task = session_contract(root, catalog, schema_errors, task_errors)
    if os.path.lexists(root / DESKTOP_MIGRATION):
        # Preserve the historical query already checked by guide_static.
        # No selector or newly introduced path is available to static copies.
        if not author_exact_files(root, UPLOAD_PINS):
            raise ValueError("A report input snapshot cannot issue work")
        desktop = desktop_contract(root, catalog, schema_errors, task_errors)
        desktop_snapshot(root, Path.cwd())
        return previous + (session_inventory(task), desktop_inventory(desktop)), []
    if upload_present(root):
        # The historical PR227 fixture cannot read later commits. Match one
        # complete, immutable set here. Never select a task from a static copy.
        if (not author_exact_files(root, UPLOAD_PINS)
                or not any(pins.keys() == UPLOAD_FILES and author_exact_files(root, pins)
                           for pins in (UPLOAD_ORIGINAL, UPLOAD_FROZEN, INPUT_REVIEWED, FIELD_REVIEWED))):
            raise ValueError("Incomplete or mixed report upload inventory")
    elif not author_exact_files(root, {name: SESSION_PRODUCT[name] for name in SESSION_ADDITIONS}):
        raise ValueError("Incomplete or changed report session inventory")
    return previous + (session_inventory(task),), []


def session_inventory(task):
    # Existing files remain visible without authorising edits on another branch.
    entry = dict(task, task_id=SESSION_INVENTORY, branch="", allowed_paths=sorted(SESSION_ADDITIONS))
    return entry, SESSION_ADDITIONS


def session_present(root):
    return any(os.path.lexists(root / name) for name in SESSION_PINS)


def session_contract(root, catalog, schema_errors, task_errors):
    if not author_exact_files(root, SESSION_PINS):
        raise ValueError("Incomplete or altered report session registration")
    task = json.loads((root / SESSION_TASK).read_bytes())
    schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
    source = json.loads((root / V10_SOURCE).read_bytes())
    if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
            or (task["task_id"], task["branch"], task["base_commit"], task["allowed_paths"])
            != (REPORT_DOCS_ISSUE, SESSION_BRANCH, SESSION_BASE, sorted(SESSION_FILES))):
        raise ValueError("Report session contract differs")
    return task


def session_checkout(root, meta, active, releases):
    """Preserve PR235 and check the registration, repair and application in order."""
    git, ref = meta["git"], meta["ref"]
    if (releases[:3] != [GUIDE_RELEASE, "c5c4451ef278e17734f4381e9e2d66c3ddf17b6b", SESSION_BASE]
            or ref(root, SESSION_BASE + "^{tree}") != SESSION_TREE
            or git(root, "rev-parse", "--is-shallow-repository").strip() != b"false"
            or not author_exact_files(root, SESSION_PINS)):
        raise ValueError("Report session requires the complete PR235 history and registration")
    # The historical label applies to the original files even after the two
    # journey files change. The actual checkout is verified separately below.
    for name, digest in LABEL_WEB.items():
        if _sh(git(root, "show", SESSION_BASE + ":" + name)) != digest:
            raise ValueError("Original source label differs")
    if active == SESSION_BRANCH or len(releases) == 6:
        if not author_exact_files(root, SESSION_PRODUCT):
            raise ValueError("The nine report session files differ from the reviewed candidate")
    elif len(releases) > 6:
        editable = DESKTOP_FILES if desktop_product(active, releases) else UPLOAD_FILES
        unchanged = {p: digest for p, digest in SESSION_PRODUCT.items() if p not in editable}
        if not author_exact_files(root, unchanged):
            raise ValueError("Report session changes outside upload scope")
    elif not author_exact_files(root, LABEL_WEB):
        raise ValueError("The registration cannot change the label files")
    if active is None and (git(root, "branch", "--show-current").strip() not in (b"", b"main")
                           or os.environ.get("PR_HEAD_SHA") or os.environ.get("GITHUB_HEAD_REF")):
        raise ValueError("An issued checkout cannot replay a report session branch")


def issued_v7_branch(branch):
    return branch in (GUIDE_ISSUER, GUIDE_CORRECTION, GUIDE_BRANCH,
                      SESSION_ISSUER, SESSION_CORRECTION, SESSION_BRANCH,
                      UPLOAD_ISSUER, UPLOAD_BRANCH, UPLOAD_CORRECTION, UPLOAD_REISSUE,
                      INPUT_ISSUER, INPUT_BRANCH, FIELD_ISSUER, FIELD_BRANCH,
                      REFRESH_ISSUER, REFRESH_BRANCH, DESKTOP_ISSUER, DESKTOP_BRANCH) or _guide_prior_branch(branch)


def guide_contract(root, catalog, schema_errors, task_errors):
    if not author_exact_files(root, GUIDE_PINS):
        raise ValueError("Incomplete or altered documentation registration")
    author_task(root)
    task = json.loads((root / GUIDE_TASK).read_bytes())
    schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
    source = json.loads((root / V10_SOURCE).read_bytes())
    if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
            or (task["task_id"], task["branch"], task["base_commit"], task["allowed_paths"])
            != (REPORT_DOCS_ISSUE, GUIDE_BRANCH, GUIDE_BASE, sorted(GUIDE_PATHS))):
        raise ValueError("Documentation task does not match the approved successor")
    return task


def guide_inventory(root):
    if os.path.lexists(root / GUIDE_REMOVED) or not author_exact_files(
            root, {k: v for k, v in GUIDE_REVISED.items() if k != GUIDE_REMOVED}):
        raise ValueError("Documentation entries or deletion differ from the reviewed candidate")
    verify_guide_permalink((root / GUIDE_BASELINE).read_bytes())


def verify_guide_permalink(baseline):
    if (baseline.count(GUIDE_PERMALINK.encode()) != 1 or
            _sh(baseline.replace(GUIDE_PERMALINK.encode(),
                                 b"../../apps/api/src/apbra_api/foundry_v10_report_transport.py", 1))
            != GUIDE_TEXT[GUIDE_BASELINE]):
        raise ValueError("Documentation change exceeds the approved permanent link")


# The PR231 test repository can see neither PR235 nor PR243. Its unchanged
# test copies the current 22 documents. These zero-based reverse line edits
# recover the original inputs only for that non-authorising reconstruction.
# Both the complete replacement set and all original hashes must match.
GUIDE_FIXTURE_EDITS = {
    "MVP-ACCEPTANCE-CRITERIA.md": (
        (2, 5, (
            '**Open milestone** — Generate a fresh editable Power BI project in a signed-in APBRA session and download the original from APBRA. These are product tests. They do not make report accuracy a condition for user downloads.\n',
        )),
    ),
    "README.md": (
        (27, 29, (
        )),
        (20, 21, (
            'Sharing a request with a colleague in the same organisation gives that person the same request rights as the creator, including access to the conversation, inputs and report versions. Organisation membership alone gives no access to private requests.\n',
        )),
        (4, 11, (
            '**First delivery goal** — A signed-in user can download a fresh, editable project through **Create report**. Live acceptance of this journey is pending. See the [implementation baseline](docs/decisions/implementation-baseline.md) for what the current release supports.\n',
        )),
    ),
    "apps/api/README.md": (
        (18, 20, (
        )),
        (11, 12, (
            '- A user may download the original independently of business-quality or publication decisions. Sharing with an active colleague in the same organisation grants equal rights to this request only.\n',
        )),
        (4, 5, (
            'Read the [report contract](../../REQUIREMENTS.md) and [implementation status](../../docs/decisions/implementation-baseline.md) before changing the service. A fresh signed-in download still needs live acceptance.\n',
        )),
    ),
    "apps/web/README.md": (
        (50, 51, (
            'Local tests exercise browser behaviour and access controls. The [live acceptance run](../../MVP-ACCEPTANCE-CRITERIA.md) additionally needs a real response, matching original bytes and a browser download.\n',
        )),
        (12, 13, (
            'Sharing makes an active colleague in the same organisation an equal co-owner of the request. Make the extent of access clear before sharing, including source data, the complete conversation and report versions.\n',
        )),
        (7, 8, (
            '2. Save the goal and attach the data the agent may use. Reopen the request to check that the inputs are present.\n',
        )),
        (2, 3, (
            'The web application gives business users one place to request, refine and download an editable Power BI report. The first live download from an ordinary signed-in request remains an [open acceptance test](../../MVP-ACCEPTANCE-CRITERIA.md).\n',
        )),
    ),
    "docs/decisions/implementation-baseline.md": (
        (15, 20, (
            '## Decisions for the next implementation\n',
        )),
        (8, 14, (
            '| Application foundation | The repository contains a React/Vite web application, FastAPI, PostgreSQL, sessions, organisation settings, private requests and protected content storage. | Verify the complete journey with a fresh live response in the intended organisation. |\n',
            '| Agent selection | [PR 229](https://github.com/haseebulhaque/apbra/pull/229) connected the tenant-selected Foundry route. [PR 231](https://github.com/haseebulhaque/apbra/pull/231) addressed supported response metadata. | Reconcile the existing file retrieval and save checks with the new download decision, then prove the result through the browser. |\n',
            '| File delivery | The [released transport](https://github.com/haseebulhaque/apbra/blob/f5beefad944467b494b101844fdfd5f20af6c629/apps/api/src/apbra_api/foundry_v10_report_transport.py) still checks for exclusive writer evidence. This can block retrieval even when Foundry returns a file reference. | Align retrieval with the MVP decision below. Show that the same live attempt yields a saved original, a matching browser download and a repeat download after sign-in. |\n',
            '| Power BI Desktop | A manually generated maintenance project opened, refreshed, accepted edits and reopened. | Repeat those checks on the actual APBRA download. |\n',
            '| Collaboration | The requirements define private requests, equal co-ownership, full conversation history and version restore. | Verify each right and operation, including access after revocation. |\n',
        )),
        (2, 3, (
            'The first milestone is an ordinary signed-in request that returns an editable Power BI project through APBRA. The [report contract](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/9404417) defines the intended behaviour. The [delivery checkpoint](https://arkitektz.atlassian.net/wiki/spaces/APBRA/pages/6422580) records what has actually been demonstrated.\n',
        )),
    ),
    "docs/engineering/codex-handoff.md": (
        (21, 24, (
            '1. **Check the gap.** Tenant routing and response metadata support have merged. Trace the remaining retrieval and protected save checks against the current report contract. Do not mark the browser download complete from the merge alone.\n',
        )),
        (19, 20, (
            '## Next engineering work after documentation\n',
        )),
        (4, 5, (
            'Demonstrate one live maintenance report from **Create report** through browser download. The agent selected in the organisation’s **Tenant settings** clarifies the requirement and compiles the complete editable Power BI project. APBRA handles permissions, conversation history, storage and delivery. Follow the [engineering contract](../../AGENTS.md) before changing any files.\n',
        )),
        (2, 3, (
            '## Current goal\n',
        )),
    ),
}


def verify_guide_fixture(root):
    unchanged = {p: v for p, v in GUIDE_REVISED.items() if p != GUIDE_REMOVED}
    if (os.path.lexists(root / GUIDE_REMOVED)
            or not author_exact_files(root, unchanged | REFRESH_TEXT)
            or GUIDE_FIXTURE_EDITS.keys() != REFRESH_FILES):
        raise ValueError("Incomplete documentation fixture")
    for name, edits in GUIDE_FIXTURE_EDITS.items():
        lines = (root / name).read_bytes().decode("utf-8").splitlines(keepends=True)
        for start, stop, original in edits:
            lines[start:stop] = original
        restored = "".join(lines).encode("utf-8")
        if _sh(restored) != GUIDE_REVISED[name]:
            raise ValueError("Historical documentation fixture differs")
        if name == GUIDE_BASELINE:
            verify_guide_permalink(restored)


def guide_checkout(root):
    """Prove actual history and disk before consulting any previous registration."""
    reader, meta = author_readers(root)
    reader["require_checkout"](root, meta)
    git, ref, changed = meta["git"], meta["ref"], meta["changed"]
    main, head = ref(root, meta["MAIN"]), ref(root, "HEAD")
    if (reader["parents"](root, git, GUIDE_BASE) != GUIDE_PARENTS
            or ref(root, GUIDE_BASE + "^{tree}") != GUIDE_TREE
            or ref(root, GUIDE_PARENTS[1] + "^{tree}") != GUIDE_TREE
            or not meta["ancestor"](root, GUIDE_BASE, main)
            or git(root, "status", "--porcelain", "--untracked-files=all", "-z")):
        raise ValueError("Documentation requires a clean checkout and the reviewed PR231 base")

    # Full first-parent sequence, with no interleaving or cumulative authority.
    previous = GUIDE_BASE
    releases = git(root, "rev-list", "--first-parent", "--reverse",
                   GUIDE_BASE + ".." + main).decode().split()
    steps = ((GUIDE_ISSUER, GUIDE_PACKET), (GUIDE_BRANCH, GUIDE_PATHS))
    actual = bool(releases and releases[0] == GUIDE_RELEASE)
    if actual:
        steps = (steps[0], (GUIDE_CORRECTION, GUIDE_REPAIR), steps[1])
    elif releases:
        # A historical four-file reconstruction uses this exact checker on PR231.
        # A different merge of the original issuer must never unlock the correction.
        if not author_exact_entries(root, git, releases[0], GUIDE_PINS | {AUTHOR_HELPER: _author_pin}):
            raise ValueError("Unrecognised documentation issuer")
    session = session_present(root)
    if session:
        steps += ((SESSION_ISSUER, SESSION_PACKET),)
        # Historical tests reconstruct the registration on PR235. Only the
        # actual PR236 merge can issue the repair, then the frozen application.
        if len(releases) >= 4 and releases[3] == SESSION_REGISTRATION:
            steps += ((SESSION_CORRECTION, SESSION_REPAIR), (SESSION_BRANCH, SESSION_FILES))
    upload = upload_present(root)
    if upload:
        if not session or releases[5:6] != [UPLOAD_BASE]:
            raise ValueError("Report upload cannot precede PR238")
        steps += ((UPLOAD_ISSUER, UPLOAD_PACKET),)
        if releases[6:7] == [UPLOAD_REGISTRATION]:
            steps += ((UPLOAD_CORRECTION, UPLOAD_REPAIR),)
            if releases[7:8] == [INPUT_REGISTRATION]:
                steps += ((INPUT_ISSUER, UPLOAD_REPAIR),)
                if releases[8:9] == [FIELD_BASE]:
                    steps += ((FIELD_ISSUER, UPLOAD_REPAIR),)
                    if releases[9:10] == [REFRESH_BASE]:
                        steps += ((REFRESH_ISSUER, REFRESH_PACKET), (REFRESH_BRANCH, REFRESH_FILES))
                    else:
                        steps += ((FIELD_BRANCH, UPLOAD_FILES),)
        else:
            # The original registration tests reconstruct their own issuer.
            steps += ((UPLOAD_BRANCH, UPLOAD_FILES),)
    desktop = releases[11:12] == [DESKTOP_BASE]
    if desktop:
        steps += ((DESKTOP_ISSUER, DESKTOP_PACKET), (DESKTOP_BRANCH, DESKTOP_FILES))
    if len(releases) > len(steps):
        raise ValueError("Unexpected release after the documentation successor")
    for revision, (branch, paths) in zip(releases, steps):
        if (reader["parents"](root, git, revision)[0] != previous
                or not meta["owner_merge"](root, revision, branch, paths)):
            raise ValueError("Wrong documentation merge or release order")
        previous = revision
    if previous != main:
        raise ValueError("Invalid documentation ancestry")
    active = None
    if head != main:
        if len(releases) == len(steps):
            raise ValueError("Documentation authority already consumed")
        active, expected = steps[len(releases)]
        parents = reader["parents"](root, git, head)
        attached = git(root, "branch", "--show-current").decode().strip()
        if attached:
            if (attached != active or parents != [main]
                    or os.environ.get("PR_HEAD_SHA") not in (None, "", head)
                    or os.environ.get("GITHUB_HEAD_REF") not in (None, "", active)
                    or os.environ.get("GITHUB_BASE_REF") not in (None, "", "main")
                    or os.environ.get("GITHUB_HEAD_REF") and os.environ.get("GITHUB_BASE_REF") != "main"):
                raise ValueError("Wrong documentation branch or parent")
        elif (len(parents) != 2 or parents[0] != main
              or os.environ.get("GITHUB_HEAD_REF") != active
              or os.environ.get("GITHUB_BASE_REF") != "main"
              or os.environ.get("PR_HEAD_SHA") != parents[1]
              or reader["parents"](root, git, parents[1]) != [main]
              or ref(root, head + "^{tree}") != ref(root, parents[1] + "^{tree}")):
            raise ValueError("Invalid hosted documentation checkout")
        if changed(root, main, head) != expected:
            raise ValueError("Incomplete or mixed documentation change")
    elif not releases:
        raise ValueError("Registration is absent from the base")

    # Check all real entries, including modes and bytes hidden by Git index flags.
    for row in git(root, "ls-tree", "-rz", head).split(b"\0")[:-1]:
        entry, name = row.split(b"\t", 1)
        mode, kind, oid = entry.split()
        path = name.decode()
        if mode != b"100644" or kind != b"blob" or not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Unsafe documentation checkout entry")
        content = (root / path).read_bytes()
        if hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest().encode() != oid:
            raise ValueError("Working file differs from committed entry")
    if actual:
        if len(releases) < 2 and active != GUIDE_CORRECTION:
            raise ValueError("Historical correction has not been issued")
        if (not author_exact_files(root, GUIDE_HISTORY | GUIDE_PINS | {AUTHOR_HELPER: _author_pin})
                or not v3_safe(root) or not safe(root, WRAPPER)):
            raise ValueError("Incorrect historical correction packet")
        maintenance_preimage((root / WRAPPER).read_bytes())
    if session:
        session_checkout(root, meta, active, releases)
    if upload:
        upload_checkout(root, meta, active, releases)
    if desktop and (active or len(releases) > 12):
        desktop_checkout(root, meta, active, releases)
    if releases[9:10] == [REFRESH_BASE] and (active == REFRESH_BRANCH or len(releases) >= 12):
        # Check the complete old inventory at its immutable release. Only the
        # six registered paths may differ in the current checkout.
        previous = {k: v for k, v in GUIDE_REVISED.items() if k != GUIDE_REMOVED}
        if (not author_exact_entries(root, git, REFRESH_BASE, previous)
                or os.path.lexists(root / GUIDE_REMOVED)
                or not author_exact_files(root, previous | REFRESH_TEXT)):
            raise ValueError("Unapproved guide replacement")
        verify_guide_permalink(git(root, "show", REFRESH_BASE + ":" + GUIDE_BASELINE))
    elif (guide_readback_only(active, releases)
          and author_exact_files(root, REFRESH_TEXT)):
        verify_guide_fixture(root)
    elif len(releases) >= (3 if actual else 2) or active == GUIDE_BRANCH:
        guide_inventory(root)
    if releases and changed(root, releases[0], head) & (GUIDE_PINS.keys() if actual else GUIDE_PACKET):
        raise ValueError("Documentation registration changed after release")
    return active, releases, reader, meta


def guide_readback_only(active, releases):
    # PR231-era comparisons exercise the prior checkout shape and unchanged
    # receiver, but cannot grant documentation or subsequent product authority.
    return bool(releases and releases[0] != GUIDE_RELEASE
                and (active == GUIDE_BRANCH or len(releases) > 1))


from contextlib import contextmanager


@contextmanager
def guide_predecessor(root, reader, meta):
    """Run the original checks on an isolated, verified checkout of their exact base."""
    import runpy
    import tempfile

    git = meta["git"]
    with tempfile.TemporaryDirectory(prefix="apbra-documentation-base-") as work:
        prior = Path(work)
        git(prior, "init", "-q", "-b", "main")
        git(prior, "fetch", "--no-tags", str(root.resolve()), GUIDE_BASE + ":" + meta["MAIN"],
            reader["FROZEN"] + ":refs/fixtures/invitation")
        git(prior, "switch", "-C", "main", GUIDE_BASE)
        if (meta["ref"](prior, "HEAD^{tree}") != GUIDE_TREE
                or not author_exact_files(prior, {
                    WRAPPER: "91498b2aa89d7522871e2298482a4c13d6a8e1404b4f0d8c461a0d90b9db45cf",
                    AUTHOR_HELPER: "6553f2a0eb4cd86a1bac61a86f86b37bd092399f5d91673d456126b26df6c141"})):
            raise ValueError("Unverified documentation predecessor")
        yield prior, runpy.run_path(prior / WRAPPER)


def verify_isolated_copy_receiver_fixture(root, receiver):
    """Keep the API's historical inverse bound to the real, unchanged receiver."""
    if not any(os.path.lexists(root / name) for name in GUIDE_PINS):
        return _guide_prior_receiver(root, receiver)
    path = root / COPY_FIXTURE_RECEIVER
    if (receiver.is_symlink() or receiver.resolve() != path.resolve()
            or not safe(root, COPY_FIXTURE_RECEIVER)):
        raise ValueError("Wrong documentation receiver")
    _, _, reader, meta = guide_checkout(root)
    author_task(root)
    if not author_exact_files(root, GUIDE_PINS):
        raise ValueError("Documentation registration differs")
    with guide_predecessor(root, reader, meta) as (prior, module):
        original = prior / COPY_FIXTURE_RECEIVER
        if path.read_bytes() != original.read_bytes():
            raise ValueError("Documentation cannot replace the receiver")
        module["verify_isolated_copy_receiver_fixture"](prior, original)


def qualified_paths(root, checker, identity, branch, paths, overlap, candidate):
    if not any(os.path.lexists(root / name) for name in GUIDE_PINS):
        return _guide_prior_qualified(root, checker, identity, branch, paths, overlap, candidate)
    if (identity, branch, paths) != checker["delivery_context"](root):
        return set()
    active, releases, reader, meta = guide_checkout(root)
    if guide_readback_only(active, releases):
        return set()
    if not author_exact_files(root, GUIDE_PINS) or (active and active != branch):
        return set()
    author_task(root)
    with guide_predecessor(root, reader, meta) as (prior, module):
        context = checker["delivery_context"](prior)
        # The predecessor supplies only its original qualification. The actual
        # report session, if present, was checked independently by guide_checkout.
        qualified = module["qualified_paths"](prior, checker, *context, overlap, candidate)
    if not qualified or not desktop_product(active, releases):
        return qualified
    # Only the report input child may supersede the tenant settings source.
    # Retain the historical settings snapshot and the bootstrap validator.
    expected = (REPORT_DOCS_ISSUE, DESKTOP_BRANCH, DESKTOP_FILES) if active else (None, "main", set())
    settings = "apps/api/src/apbra_api/tenant_settings.py"
    original = {settings: "df030db277f434a9d9103a8a34ed85a90c21e06dc9885af251ca73386c6021af"}
    if ((identity, branch, paths) != expected
            or not author_exact_entries(root, meta["git"], DESKTOP_BASE, original)):
        return set()
    return qualified | {settings}


def guide_static(root, catalog, schema_errors, task_errors, identity, branch, paths):
    """Historical non-Git copies may inventory files, never issue either change."""
    import shutil
    import tempfile

    args = catalog, schema_errors, task_errors, identity, branch, paths
    if not safe(root, V10_ADR) or _sh((root / V10_ADR).read_bytes()) != GUIDE_TEXT[V10_ADR]:
        return _guide_prior_stage(root, *args)
    # The historical fixture suites use placeholders for deleted files. Only
    # restore the exact approved replacement entries required by the old rules.
    source = Path(__file__).resolve().parents[1]
    # The tenant snapshot stops at PR227. Its original guide entries are identical
    # to PR231. Read that shared tree only for non-authorising fixture inventory.
    snapshot = "57b233b309393a183e881141dc3b5dbf96ade5de"
    if git(source, "--no-replace-objects", "rev-parse", snapshot + "^{tree}").strip() != (
            b"6404eae42a674572c4f4fdf535ae44fdf143eae6"):
        raise ValueError("Unexpected historical inventory tree")
    with tempfile.TemporaryDirectory(prefix="apbra-guide-inventory-") as folder:
        previous = Path(folder) / "inventory"
        shutil.copytree(root, previous, symlinks=True)
        # Static fixture copies can recognise the complete replacement set
        # for inventory only. They cannot issue a task or mix the two sets.
        refreshed = any(author_exact_files(root, {p: v}) for p, v in REFRESH_TEXT.items())
        if refreshed and not author_exact_files(root, REFRESH_TEXT):
            raise ValueError("Mixed guide inventory")
        inventory = GUIDE_REVISED | REFRESH_TEXT if refreshed else GUIDE_REVISED
        for path, digest in inventory.items():
            if digest is None or not safe(root, path):
                continue
            current = (root / path).read_bytes()
            if _sh(current) == digest and not (root / path).stat().st_mode & 0o111:
                (previous / path).write_bytes(git(source, "--no-replace-objects", "show", snapshot + ":" + path))
        return _guide_prior_stage(previous, *args)


def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    stages = {GUIDE_ISSUER: GUIDE_PACKET, GUIDE_CORRECTION: GUIDE_REPAIR, GUIDE_BRANCH: GUIDE_PATHS}
    stages.update({SESSION_ISSUER: SESSION_PACKET, SESSION_CORRECTION: SESSION_REPAIR,
                   SESSION_BRANCH: SESSION_FILES, UPLOAD_ISSUER: UPLOAD_PACKET,
                   UPLOAD_BRANCH: UPLOAD_FILES, UPLOAD_CORRECTION: UPLOAD_REPAIR,
                   UPLOAD_REISSUE: UPLOAD_FILES, INPUT_ISSUER: UPLOAD_REPAIR,
                   INPUT_BRANCH: UPLOAD_FILES, FIELD_ISSUER: UPLOAD_REPAIR,
                   FIELD_BRANCH: UPLOAD_FILES, REFRESH_ISSUER: REFRESH_PACKET,
                   REFRESH_BRANCH: REFRESH_FILES, DESKTOP_ISSUER: DESKTOP_PACKET,
                   DESKTOP_BRANCH: DESKTOP_FILES})
    selected = branch in stages
    present = any(os.path.lexists(root / name) for name in GUIDE_PINS)
    if not present:
        if selected or session_present(root) or upload_present(root) or paths and paths & GUIDE_PINS.keys():
            return (), ["Documentation registration missing"]
        return _guide_prior_stage(root, catalog, schema_errors, task_errors, identity, branch, paths)
    try:
        task = guide_contract(root, catalog, schema_errors, task_errors)
        if not os.path.lexists(root / ".git"):
            if selected or paths and paths & (GUIDE_PINS.keys() | SESSION_PINS.keys() | UPLOAD_PINS.keys() | REFRESH_PINS.keys() | DESKTOP_PINS.keys()):
                raise ValueError("Static inventory cannot issue documentation")
            return session_static(root, catalog, schema_errors, task_errors, identity, branch, paths)
        active, releases, reader, meta = guide_checkout(root)
        if guide_readback_only(active, releases):
            raise ValueError("Reconstructed history cannot authorise the documentation successor")
        if (identity == "report-input-inventory"
                or branch != DESKTOP_BRANCH and paths and DESKTOP_MIGRATION in paths):
            raise ValueError("Report input inventory cannot authorise changes")
        if identity == SESSION_INVENTORY or (
                branch not in (SESSION_BRANCH, UPLOAD_BRANCH, FIELD_BRANCH, DESKTOP_BRANCH)
                and paths and paths & SESSION_ADDITIONS):
            raise ValueError("Report session inventory cannot authorise changes")
        if selected:
            if branch != active or identity != REPORT_DOCS_ISSUE or paths != stages[branch]:
                raise ValueError("Documentation task, checkout and changed paths disagree")
        elif paths and paths & (GUIDE_PINS.keys() | SESSION_PINS.keys() | UPLOAD_PINS.keys() | REFRESH_PINS.keys() | DESKTOP_PINS.keys()):
            raise ValueError("Only the registration may select its contract or test")
        # Historical task queries retain their original identity, branch, paths
        # and rejection rules. They never acquire either new branch's authority.
        query = (None, None, None) if selected else (identity, branch, paths)
        with guide_predecessor(root, reader, meta) as (prior, module):
            authorities, faults = module["stage_authorities"](
                prior, catalog, schema_errors, task_errors, *query)
        if session_present(root) and not faults:
            session = session_contract(root, catalog, schema_errors, task_errors)
            if selected and active == SESSION_ISSUER:
                issuer = dict(session, execution_id="APBRA-160-20261224-TENANT-REPORT-REGISTRATION",
                              branch=SESSION_ISSUER, allowed_paths=sorted(SESSION_PACKET),
                              objective="Register the separate local report session integration.",
                              restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"])
                return authorities + ((issuer, SESSION_PACKET),), []
            if selected and active == SESSION_CORRECTION:
                repair = dict(session, execution_id="APBRA-160-20261224-TENANT-SESSION-INVENTORY",
                              branch=SESSION_CORRECTION, base_commit=SESSION_REGISTRATION,
                              allowed_paths=sorted(SESSION_REPAIR),
                              objective="Preserve historical inventory during report session qualification.",
                              restricted_paths=["apps/**", "docs/**", ".github/**", "tasks/**", "tests/**", "infra/**"])
                return authorities + ((repair, SESSION_REPAIR),), []
            if upload_present(root):
                upload = upload_contract(root, catalog, schema_errors, task_errors)
                if selected and active == UPLOAD_ISSUER:
                    issuer = dict(upload, execution_id=upload["execution_id"] + "-REGISTRATION",
                                  branch=UPLOAD_ISSUER, allowed_paths=sorted(UPLOAD_PACKET),
                                  objective="Register the separate saved requirements and upload correction.",
                                  restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"])
                    return authorities + (session_inventory(session), (issuer, UPLOAD_PACKET)), []
                if selected and active == UPLOAD_CORRECTION:
                    repair = dict(upload, execution_id="APBRA-160-20270101-UPLOAD-INVENTORY",
                                  branch=active, base_commit=UPLOAD_REGISTRATION,
                                  allowed_paths=sorted(UPLOAD_REPAIR),
                                  objective="Preserve non-authorising historical report upload inventory.",
                                  restricted_paths=["apps/**", "docs/**", ".github/**", "tasks/**", "tests/**", "infra/**"])
                    return authorities + (session_inventory(session), (repair, UPLOAD_REPAIR)), []
                if selected and active == INPUT_ISSUER:
                    registration = dict(
                        upload, execution_id="APBRA-160-20270102-REPORT-INPUT-REGISTRATION",
                        branch=active, base_commit=INPUT_REGISTRATION,
                        allowed_paths=sorted(UPLOAD_REPAIR),
                        objective="Bind protected report inputs to the unchanged upload interface.",
                        restricted_paths=["apps/**", "docs/**", ".github/**", "tasks/**", "tests/**", "infra/**"],
                    )
                    return authorities + (session_inventory(session), (registration, UPLOAD_REPAIR)), []
                if selected and active == FIELD_ISSUER:
                    registration = dict(
                        upload, execution_id="APBRA-160-20270102-REPORT-FIELD-REGISTRATION",
                        branch=active, base_commit=FIELD_BASE,
                        allowed_paths=sorted(UPLOAD_REPAIR),
                        objective="Register the protected field checks with the frozen upload interface.",
                        restricted_paths=["apps/**", "docs/**", ".github/**", "tasks/**", "tests/**", "infra/**"],
                    )
                    return authorities + (session_inventory(session), (registration, UPLOAD_REPAIR)), []
                if releases[11:12] == [DESKTOP_BASE] and (active or len(releases) > 12):
                    desktop = desktop_contract(root, catalog, schema_errors, task_errors)
                    if selected and active == DESKTOP_ISSUER:
                        registration = dict(
                            desktop, execution_id="APBRA-160-20270102-REPORT-DESKTOP-INPUTS-REGISTRATION",
                            branch=active, allowed_paths=sorted(DESKTOP_PACKET),
                            objective="Register the scoped report inputs and Desktop corrections.",
                            restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"],
                        )
                        return authorities + (session_inventory(session), (registration, DESKTOP_PACKET)), []
                    if selected and active == DESKTOP_BRANCH:
                        product = dict(desktop, base_commit=releases[12])
                        return authorities + ((product, DESKTOP_FILES),), []
                    if desktop_product(active, releases):
                        return authorities + (session_inventory(session), desktop_inventory(desktop)), []
                if selected and active in (REFRESH_ISSUER, REFRESH_BRANCH):
                    refresh = refresh_contract(root, catalog, schema_errors, task_errors)
                    history = authorities + (session_inventory(session),)
                    if active == REFRESH_ISSUER:
                        registration = dict(
                            refresh, execution_id="APBRA-160-20270102-MVP-GUIDE-REGISTRATION",
                            branch=active, allowed_paths=sorted(REFRESH_PACKET),
                            objective="Register the separate six-file guide correction.",
                            restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"],
                        )
                        return history + ((registration, REFRESH_PACKET),), []
                    return history + ((dict(refresh, base_commit=releases[10]), REFRESH_FILES),), []
                if selected and active == FIELD_BRANCH:
                    reissue = dict(upload, execution_id=upload["execution_id"] + "-FIELDS",
                                   branch=active, base_commit=releases[9])
                    return authorities + ((reissue, UPLOAD_FILES),), []
                if selected and active == UPLOAD_BRANCH:
                    return authorities + ((dict(upload, base_commit=releases[6]), UPLOAD_FILES),), []
            if (selected and active == SESSION_BRANCH) or (len(releases) == 6 and not upload_present(root)):
                return authorities + ((dict(session, base_commit=releases[4]), SESSION_FILES),), []
            if active == SESSION_BRANCH or upload_present(root):
                return authorities + (session_inventory(session),), []
        if faults or not selected:
            return authorities, faults
        if active == GUIDE_CORRECTION:
            correction = dict(task, assigned_agent="APBRA-DEVOPS", branch=GUIDE_CORRECTION,
                              execution_id="APBRA-160-20261224-DOC-HISTORY",
                              base_commit=GUIDE_RELEASE, allowed_paths=sorted(GUIDE_REPAIR),
                              objective="Preserve historical document tests for the PR233 successor.",
                              restricted_paths=["apps/**", "docs/**", ".github/**", "tasks/**", "infra/**"])
            return authorities + ((correction, GUIDE_REPAIR),), []
        if active == GUIDE_ISSUER:
            registration = dict(task, assigned_agent="APBRA-DEVOPS", branch=GUIDE_ISSUER,
                                execution_id=task["execution_id"] + "-ISSUANCE",
                                allowed_paths=sorted(GUIDE_PACKET),
                                restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"])
            return authorities + ((registration, GUIDE_PACKET),), []
        if active == GUIDE_BRANCH:
            return authorities + ((dict(task, base_commit=releases[-1]), GUIDE_PATHS),), []
        return authorities, []
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["Documentation registration denied: " + str(error)]
