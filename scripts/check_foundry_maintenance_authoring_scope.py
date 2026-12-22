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


def tenant_transition(root, reader, meta, raw, main, head):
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
                  and meta["matches_commit"](root, changes, revision, raw)):
                product_base = revision
            elif (previous == product_base and changes == TENANT_FILES
                  and meta["owner_merge"](root, revision, TENANT_PRODUCT, changes)
                  and meta["matches_commit"](root, changes, revision, raw)):
                released = revision
            else:
                raise ValueError("Unexpected tenant report transition")
        if released:
            covered[revision] = TENANT_EXISTING
            if len(parents) == 2 and meta["ref"](root, revision + "^{tree}") == meta["ref"](root, parents[1] + "^{tree}"):
                covered[parents[1]] = TENANT_EXISTING
        previous = revision

    if correcting and not product_base:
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
    if implemented and correcting and not author_exact_files(root, TENANT_FROZEN):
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
    # Project only the already proved replacement of the three runtime entries
    # into their PR226 bytes. The new API test has no earlier history.
    reader, meta = _tenant_previous_inputs(root, modules)
    state = author_state(root)
    direct = state[4] if state else None
    if not direct or not (direct[3] or direct[4] == TENANT_PRODUCT):
        return reader, meta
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
    if _sh(data) in (AUTHOR_OLD_WRAPPER, AUTHOR_CORRECTION_WRAPPER, INDEX_WRAPPER, TENANT_ISSUED_WRAPPER):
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
    if inventory and not tenant_direct_present(root):
        raise ValueError("Tenant inventory requires its original registration")
    if tenant_direct_present(root):
        tenant_direct_task(root)
        if (not indexing or not meta["ancestor"](root, TENANT_BASE, main)
                or not tenant_predecessors(root, reader, meta)):
            raise ValueError("Tenant connection requires the protected PR225 and PR226 releases")
        direct = tenant_transition(root, reader, meta, raw, main, head)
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
    return correction if corrected else registered, active, label, index_issuer, direct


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
        TENANT_ISSUER, TENANT_PRODUCT, INVENTORY_BRANCH,
    } or _author_previous_branch(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    scopes = {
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
                                               | INVENTORY_PINS.keys() | {TENANT_REGRESSION}))):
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
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["Maintenance authoring scope denied: " + str(error)]
