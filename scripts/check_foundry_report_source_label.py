"""Pinned report provenance label authority loaded by the canonical checker."""

# APBRA-160 version-neutral report provenance.
LABEL_BASE = "c580e9c99950115c4932de4e27b1c171dc90f3f1"
LABEL_PRODUCT = "agent/APBRA-DEVOPS/APBRA-160-foundry-report-source-label"
LABEL_ISSUER = LABEL_PRODUCT + "-issuance"
LABEL_PINS = {
    "tasks/APBRA-160-foundry-report-source-label-20261205.json":
        "e004601a807f1806e3564f3b3e0e6e78ff3b1b6505af381461ccd6e09c33af8b",
    "tests/bootstrap/test_foundry_report_source_label_scope.py":
        "50d6c6b2385156b0e469f02090e27502ca318748f892251954208c1473062f57",
}
LABEL_HELPER = "scripts/check_foundry_report_source_label.py"
LABEL_PACKET = LABEL_PINS.keys() | {WRAPPER, LABEL_HELPER}
LABEL_WEB = {
    'apps/web/e2e/native-outputs.spec.ts':
        '8f8ad4bf16575260ebc11cdbaf6fd3dbfa7e61e8a4e2c948bbe59e52b6d109dd',
    'apps/web/src/BusinessReportJourney.test.tsx':
        '2c1ff89933252d6fb9cda7ca596c4ece084ae84148252f479267209f01347601',
    'apps/web/src/BusinessReportJourney.tsx':
        '47a27970662bf5ab5c68ab791e0c868f5bff837e7659d76ece400ba87a44798d',
}
_label_fixture_prefix = fixture_preimage
_label_stage = stage_authorities
_label_branch = issued_v7_branch


def label_task(root):
    for path in LABEL_PACKET:
        if not safe(root, path) or (root / path).stat().st_mode & 0o111:
            raise ValueError("Unsafe label packet")
    pins = dict(LABEL_PINS, **{LABEL_HELPER: _lh})
    if any(hashlib.sha256((root / p).read_bytes()).hexdigest() != digest for p, digest in pins.items()):
        raise ValueError("Label task or regression differs")
    checker = (root / WRAPPER).read_bytes()
    if hashlib.sha256(label_preimage(checker)).hexdigest() != "95c2007b5a7b0aea3befa4df14ae2dca5d903ea870b01e9b08cd6b15d7ac535b":
        raise ValueError("Label checker or protected predecessor differs")
    return json.loads((root / next(iter(LABEL_PINS))).read_bytes())


def label_state(root):
    if not any(os.path.lexists(root / p) for p in LABEL_PINS) or not os.path.lexists(root / ".git"):
        return None
    return historical_fixture_proof(root, "report-label-scope", lambda: label_physical(root))


def label_physical(root):
    import runpy
    label_task(root)
    for path, digest in ((INVITATION_READBACK_HELPER, INVITATION_READBACK_HELPER_SHA),
                         (METADATA_SCOPE_HELPER, INVITATION_READBACK_METADATA_SHA)):
        if not safe(root, path) or hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError("Label checkout reader differs")
    reader = runpy.run_path(root / INVITATION_READBACK_HELPER)
    meta = runpy.run_path(root / METADATA_SCOPE_HELPER)
    reader["require_checkout"](root, meta)
    git, ref, delta = (meta[k] for k in ("git", "ref", "changed"))
    main, head = ref(root, meta["MAIN"]), ref(root, "HEAD")
    raw = lambda directory, path: (directory / path).read_bytes()
    watch = LABEL_PACKET | LABEL_WEB.keys()
    if (not meta["ancestor"](root, LABEL_BASE, main) or not meta["ancestor"](root, main, head)
            or git(root, "status", "--porcelain", "--untracked-files=all", "-z")
            or not all(safe(root, p) and not (root / p).stat().st_mode & 0o111 for p in watch)
            or not meta["matches_commit"](root, watch, head, raw)):
        raise ValueError("Label scope needs the exact protected checkout")

    registered = product = active = None
    covered = {}
    before = LABEL_BASE
    visible = {WRAPPER}
    for revision in git(root, "rev-list", "--first-parent", "--reverse", LABEL_BASE + ".." + main).decode().split():
        parents = reader["parents"](root, git, revision)
        if not parents or parents[0] != before:
            raise ValueError("Label history is not an exact first-parent chain")
        changed = delta(root, before, revision)
        if changed & watch:
            if (before == LABEL_BASE and changed == LABEL_PACKET
                    and meta["owner_merge"](root, revision, LABEL_ISSUER, LABEL_PACKET)
                    and meta["matches_commit"](root, LABEL_PACKET, revision, raw)):
                registered = revision
            elif (registered and before == registered and changed == LABEL_WEB.keys()
                  and meta["owner_merge"](root, revision, LABEL_PRODUCT, changed)
                  and meta["matches_commit"](root, changed, revision, raw)):
                product = revision
                visible = visible | LABEL_WEB.keys()
            else:
                raise ValueError("Unexpected label release transition")
        if registered:
            covered[revision] = visible
            if len(parents) == 2 and ref(root, revision + "^{tree}") == ref(root, parents[1] + "^{tree}"):
                covered[parents[1]] = visible
        before = revision

    if main == LABEL_BASE and docs_checkout_candidate(root, reader, meta, raw, main, LABEL_ISSUER, LABEL_PACKET):
        active = LABEL_ISSUER
    elif not registered:
        raise ValueError("Label registration must be the ordinary first transition")
    elif delta(root, main, head) & watch:
        if main != registered or not docs_checkout_candidate(root, reader, meta, raw, main, LABEL_PRODUCT, LABEL_WEB.keys()):
            raise ValueError("Only the exact issued label product is eligible")
        active = LABEL_PRODUCT
        visible = visible | LABEL_WEB.keys()
    if (product or active == LABEL_PRODUCT) and any(
            hashlib.sha256(raw(root, p)).hexdigest() != pin for p, pin in LABEL_WEB.items()):
        raise ValueError("Label product bytes differ")
    covered[head] = visible
    return main, head, registered, product, active, covered


def _li(root, modules):
    # Expose the already proved label transition below every older projection.
    reader, meta = modules
    return download_previous_view(root, reader, meta, lambda checkout, p: (checkout / p).read_bytes(),
                                  base=LABEL_BASE, state=label_state)[:2]


_label_signedin_sources = _v10_previous_sources


def _v10_previous_sources(root):
    reader, meta, old = _label_signedin_sources(root)
    proof = label_state(root)
    if proof is None:
        return reader, meta, old
    main, head, registered, product, active, covered = proof
    # The existing signed-in readback has its own wrapper projection already.
    # Only the three independently authenticated web entries are new to it.
    web = {revision: scope & LABEL_WEB.keys() for revision, scope in covered.items()}
    reader, meta, raw = download_previous_view(
        root, reader, meta, old["raw"], base=LABEL_BASE,
        state=lambda _: (main, head, registered, product, active, web),
    )
    return reader, meta, dict(old, raw=raw)


def issued_v7_branch(branch):
    return branch in {LABEL_ISSUER, LABEL_PRODUCT} or _label_branch(branch)


@historical_fixture_invocation
def stage_authorities(root, catalog, schema_errors, task_errors, identity, branch, paths):
    selected = branch in {LABEL_ISSUER, LABEL_PRODUCT}
    try:
        state = label_state(root)
        scope = LABEL_PACKET if branch == LABEL_ISSUER else LABEL_WEB.keys()
        if selected and (not state or identity != REPORT_DOCS_ISSUE or state[4] != branch or paths != scope):
            raise ValueError("Unissued label scope")
        authorities, faults = _label_stage(root, catalog, schema_errors, task_errors, identity,
                                           None if selected else branch, None if selected else paths)
        if not any(os.path.lexists(root / p) for p in LABEL_PINS):
            return authorities, faults
        task = label_task(root)
        schema = json.loads((root / "contracts/engineering/task-contract.schema.json").read_bytes())
        source = json.loads((root / V10_SOURCE).read_bytes())
        if (schema_errors(schema, task) or task_errors(task, catalog, source) or not ready(task)
                or (task["task_id"], task["base_commit"], task["branch"], set(task["allowed_paths"]))
                != (REPORT_DOCS_ISSUE, LABEL_BASE, LABEL_PRODUCT, LABEL_WEB.keys())):
            raise ValueError("Label contract differs")
        issuer = dict(task, branch=LABEL_ISSUER, execution_id=task["execution_id"] + "-ISSUANCE",
                      allowed_paths=sorted(LABEL_PACKET), restricted_paths=["apps/**", "docs/**", ".github/**", "infra/**"])
        authorities += ((issuer, frozenset(LABEL_PACKET)),)
        if state and state[2]:
            authorities += ((dict(task, base_commit=state[2]), frozenset(LABEL_WEB)),)
        return authorities, faults
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        return (), ["Report provenance label denied: " + str(error)]
