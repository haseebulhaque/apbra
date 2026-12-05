"""Register exactly one Foundry maintenance authoring and signed receipt tool."""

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
    label_task(root)
    reader, meta = author_readers(root)
    reader["require_checkout"](root, meta)
    git, ref, delta = (meta[key] for key in ("git", "ref", "changed"))
    main, head = ref(root, meta["MAIN"]), ref(root, "HEAD")
    raw = lambda directory, path: (directory / path).read_bytes()
    frozen_label = LABEL_PACKET | LABEL_WEB.keys()
    existing = AUTHOR_PACKET | frozen_label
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
    registered = product = active = None
    watched = existing | AUTHOR_PATHS
    for revision in git(root, "rev-list", "--first-parent", "--reverse", AUTHOR_BASE + ".." + main).decode().split():
        parents = reader["parents"](root, git, revision)
        changed = delta(root, previous, revision)
        if not parents or parents[0] != previous:
            raise ValueError("Unexpected maintenance authoring first-parent chain")
        if changed & watched:
            if (previous == AUTHOR_BASE and changed == AUTHOR_PACKET
                    and meta["owner_merge"](root, revision, AUTHOR_ISSUER, changed)
                    and meta["matches_commit"](root, changed, revision, raw)):
                registered = revision
            elif (registered and previous == registered and changed == AUTHOR_PATHS
                  and meta["owner_merge"](root, revision, AUTHOR_PRODUCT, changed)
                  and meta["matches_commit"](root, changed, revision, raw)):
                product = revision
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
    elif delta(root, main, head) & watched:
        if main != registered or not docs_checkout_candidate(root, reader, meta, raw, main, AUTHOR_PRODUCT, AUTHOR_PATHS):
            raise ValueError("Only the six issued maintenance authoring paths are eligible")
        active = AUTHOR_PRODUCT
    if (product or active == AUTHOR_PRODUCT) and any(
            not safe(root, path) or (root / path).stat().st_mode & 0o111 for path in AUTHOR_PATHS):
        raise ValueError("Maintenance authoring files require regular non-executable sources")
    covered[head] = label_overlay
    label = main, head, AUTHOR_LABEL_ISSUER, AUTHOR_BASE, None, covered
    return registered, active, label


def label_state(root):
    if not author_present(root):
        return _author_previous_label_state(root)
    proof = author_state(root)
    return proof[2] if proof else _author_previous_label_state(root)


def issued_v7_branch(branch):
    return branch in {AUTHOR_ISSUER, AUTHOR_PRODUCT} or _author_previous_branch(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch in {AUTHOR_ISSUER, AUTHOR_PRODUCT}
    try:
        state = author_state(root)
        scope = AUTHOR_PACKET if branch == AUTHOR_ISSUER else AUTHOR_PATHS
        if selected and (not state or identity != REPORT_DOCS_ISSUE or state[1] != branch or paths != scope):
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
        if state and state[0]:
            authorities += ((dict(task, base_commit=state[0]), AUTHOR_PATHS),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["Maintenance authoring scope denied: " + str(error)]
