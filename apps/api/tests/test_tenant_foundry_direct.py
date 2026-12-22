"""Signed tenant admission and original-download regression tests, with offline Foundry."""

import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest
import test_foundry_report_runtime as runtime
import test_foundry_v10_report_transport as fixtures
import test_native_response_integration as workflow
from conftest import csrf, sign_in
from cryptography.exceptions import InvalidSignature
from pydantic import ValidationError
from test_foundry_memory_handoff import NONCE, Pipe
from test_foundry_v10_demo_receiver import bind, copy_acknowledgement, receiver
from test_native_response_integration import v10_confirm, v10_send

from apbra_api import foundry_memory_handoff as memory
from apbra_api.evidence import parse_evidence
from apbra_api.foundry_v10_demo_receiver import (
    V10DemoCase,
    V10DemoExchange,
    V10DemoHost,
    V10PrivatePeer,
)
from apbra_api.foundry_v10_report_transport import validate_tenant_request
from apbra_api.model_provider import COMPILER_SUPPORTED_TREND_GRAINS, ProviderCallError
from apbra_api.native_contracts import digest
from apbra_api.tenant_settings import current_settings

OTHER = (
    '\ufeffmonth,work_order_type,completed,notes\r\n'
    '2026-07,Electrical,12,"Part A, checked"\r\n'
    '2026-07,Mechanical,2,"Résumé\r\napproved"\r\n'
)
UNRELATED = "Region,Quantity\nWest,2\nEast,10\nSouth,7\n"


def tenant_scenario(tmp_path, monkeypatch, text=UNRELATED, purpose="REQUIREMENT_ANALYSIS"):
    run = fixtures.Scenario(tmp_path, purpose, pin=fixtures.synthetic_mvp_v4_pin(monkeypatch))
    context = run.request.context
    source = context["caseFiles"][0]
    raw = text.encode()
    source.update(filename="results.CSV", sourceText=text, byteCount=len(raw),
                  contentDigest=sha256(raw).hexdigest())
    context["dataStructure"] = parse_evidence(raw, source["filename"]).observed_schema
    context["generationPolicy"] = {"generation": {
        "enabled": True, "supportedTrendGrains": list(COMPILER_SUPPORTED_TREND_GRAINS),
    }}
    run.operation = replace(run.operation, source_digest=source["contentDigest"],
                            trend_grains=COMPILER_SUPPORTED_TREND_GRAINS,
                            source_byte_count=len(raw), goal="Show total quantity by region.")
    run.rebind()
    return run


def test_signed_source_exact_count_and_digest_round_trip(tmp_path, monkeypatch):
    run = tenant_scenario(tmp_path, monkeypatch)
    base, identity = bind(run)
    host = V10DemoHost(Mock(), Mock(), Mock())
    with pytest.raises(memory.HandoffError):
        host.send_grant(Pipe(b""), NONCE, base)
    with pytest.raises(ProviderCallError):
        receiver(run, base)
    case = V10DemoCase.model_validate(
        base.case.model_dump() | {"source_byte_count": len(UNRELATED.encode())}
    )
    grant = base.model_copy(update={"case": case})
    channel = Pipe(copy_acknowledgement(grant))
    host.send_grant(channel, NONCE, grant)
    plan = memory.HandoffPlan(case.company_id, grant.tenant_id, grant.client_id, grant.expires)
    peer = V10PrivatePeer(Pipe(bytes(channel.output)), host.verification_key, plan)
    received = peer.receive_grant(NONCE)
    assert received == grant
    admitted = receiver(run, received)
    assert admitted.permits(run.operation, **identity)
    for change in ({"source_byte_count": None}, {"source_byte_count": 1},
                   {"source_digest": "b" * 64}, {"source_id": uuid4()},
                   {"request_version_id": uuid4()}):
        altered = replace(run.operation, **change)
        assert not admitted.permits(altered, **identity)
        assert not peer.authorize_stage(altered)
    envelope = json.loads(channel.output[4:])
    envelope["payload"]["grant"]["case"]["source_byte_count"] += 1
    data = json.dumps(envelope).encode()
    with pytest.raises(InvalidSignature):
        V10PrivatePeer(Pipe(len(data).to_bytes(4, "big") + data),
                       host.verification_key, plan).receive_grant(NONCE)
    assert not run.requests and not run.send_bearer.called


def test_no_size_extension_for_legacy_grants_or_invalid_counts(tmp_path, monkeypatch):
    for pin in (None, fixtures.ISOLATED_COPY):
        legacy, _ = bind(fixtures.Scenario(tmp_path, pin=pin))
        encoded = legacy.case.model_dump()
        assert "source_byte_count" not in encoded
        with pytest.raises(ValidationError):
            V10DemoCase.model_validate(encoded | {"source_byte_count": 123})
    grant, _ = bind(tenant_scenario(tmp_path, monkeypatch))
    for count in (True, -1, 0, "5", 1.5):
        with pytest.raises(ValidationError):
            V10DemoCase.model_validate(grant.case.model_dump() | {"source_byte_count": count})


@pytest.mark.parametrize("stage", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
def test_different_schema_and_rows_reach_only_the_pinned_agent(tmp_path, monkeypatch, stage):
    run = tenant_scenario(tmp_path, monkeypatch, purpose=stage)
    validate_tenant_request(run.operation, run.profile, run.request)
    assert run.send().status == "RECEIVED"
    assert len(run.requests) == 1
    body = json.loads(run.requests[0].content)
    assert body["agent_reference"] == {
        "type": "agent_reference", "name": "apbra-report-builder", "version": "4"
    }
    payload = json.loads(body["input"][0]["content"])["context"]
    assert payload["caseFiles"][0]["sourceText"] == UNRELATED
    assert payload["goal"] == run.operation.goal
    assert "six synthetic" not in payload["operationInstructions"]
    assert body["tool_choice"] == (
        "none" if stage == "REQUIREMENT_ANALYSIS" else {"type": "code_interpreter"}
    )


@pytest.mark.parametrize("stage", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
def test_historical_example_also_needs_signed_size_for_live_dispatch(tmp_path, monkeypatch, stage):
    run = fixtures.Scenario(tmp_path, stage, pin=fixtures.synthetic_mvp_v4_pin(monkeypatch))
    run.operation = replace(run.operation, trend_grains=COMPILER_SUPPORTED_TREND_GRAINS)
    run.request.context["generationPolicy"] = {"generation": {
        "enabled": True, "supportedTrendGrains": list(COMPILER_SUPPORTED_TREND_GRAINS),
    }}
    run.rebind()
    run.send_access = replace(run.send_access, qualification="LIVE_METADATA_VERIFIED")
    wire = Mock(side_effect=AssertionError("No network allowed"))
    monkeypatch.setattr(fixtures.native_transport, "_wire", wire)
    with pytest.raises(ProviderCallError, match="V10_SOURCE_INVALID"):
        validate_tenant_request(run.operation, run.profile, run.request)
    with pytest.raises(ProviderCallError, match="V10_SOURCE_INVALID"):
        run.send(transport=None)
    assert not wire.called and not run.send_bearer.called and not run.authority.claimed


@pytest.mark.parametrize("stage", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
def test_different_agent_schema_blocks_even_a_matching_policy(tmp_path, monkeypatch, stage):
    run = tenant_scenario(tmp_path, monkeypatch, purpose=stage)
    run.operation = replace(run.operation, trend_grains=("MONTH",))
    run.request.context["generationPolicy"]["generation"]["supportedTrendGrains"] = ["MONTH"]
    run.rebind()
    with pytest.raises(ProviderCallError, match="V10_ROUTE_UNQUALIFIED"):
        validate_tenant_request(run.operation, run.profile, run.request)
    with pytest.raises(ProviderCallError, match="V10_ROUTE_UNQUALIFIED"):
        run.send()
    assert not run.requests and not run.send_bearer.called and not run.authority.claimed


def test_package_generation_switch_checked_at_dispatch(tmp_path, monkeypatch):
    run = tenant_scenario(tmp_path, monkeypatch, purpose="FULL_REPORT_ARTIFACT")
    run.request.context["generationPolicy"]["generation"]["enabled"] = False
    run.rebind()
    with pytest.raises(ProviderCallError, match="V10_ROUTE_UNQUALIFIED"):
        run.send()
    assert not run.requests and not run.send_bearer.called and not run.authority.claimed


@pytest.mark.parametrize("stage", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
@pytest.mark.parametrize("fault", [
    "short", "empty", "extra", "bad_quotes", "no_data", "altered_schema", "altered_text",
    "grant_count", "missing_count", "wire_count", "sampled", "duplicate", "wrong_version",
    "stale_id",
])
def test_incomplete_or_substituted_csv_never_claims_a_call(tmp_path, monkeypatch, stage, fault):
    run = tenant_scenario(tmp_path, monkeypatch, purpose=stage)
    context = run.request.context
    source = context["caseFiles"][0]
    invalid = {"short": "Region,Quantity\nWest\n", "empty": "Region,Quantity\n",
               "extra": "Region,Quantity\nWest,2,1\n",
               "bad_quotes": 'Region,Quantity\n"West,2\n', "no_data": "Region,Quantity\n,\n"}
    if fault in invalid:
        data = invalid[fault].encode()
        source.update(sourceText=invalid[fault], byteCount=len(data),
                      contentDigest=sha256(data).hexdigest())
        run.operation = replace(run.operation, source_byte_count=len(data),
                                source_digest=source["contentDigest"])
        if fault not in {"bad_quotes", "extra"}:
            context["dataStructure"] = parse_evidence(data, source["filename"]).observed_schema
    elif fault == "altered_schema":
        context["dataStructure"]["tables"][0]["rowCount"] += 1
    elif fault == "altered_text":
        source["sourceText"] = UNRELATED.replace("2", "5")
    elif fault == "grant_count":
        run.operation = replace(run.operation, source_byte_count=1)
    elif fault == "missing_count":
        run.operation = replace(run.operation, source_byte_count=None)
    elif fault == "wire_count":
        source["byteCount"] += 1
    elif fault == "sampled":
        context["fileDelivery"]["sampled"] = True
    elif fault == "duplicate":
        context["caseFiles"].append(source.copy())
    elif fault == "wrong_version":
        source["requestVersionId"] = str(uuid4())
    elif fault == "stale_id":
        source["id"] = str(uuid4())
    run.rebind()
    with pytest.raises(ProviderCallError):
        run.send()
    assert not run.requests and not run.send_bearer.called and not run.authority.claimed


@pytest.fixture
def direct(settings, database, client, request, monkeypatch):
    text = getattr(request, "param", OTHER)
    if text is None:
        text = OTHER
        original = workflow.new_settings

        def analysis_only(db, company, updates):
            policy = current_settings(db, company).settings.generation_policy.model_copy(deep=True)
            policy.generation.enabled = False
            original(db, company, updates | {"generation_policy": policy})

        monkeypatch.setattr(workflow, "new_settings", analysis_only)
    monkeypatch.setattr(fixtures, "CSV", text)
    session = sign_in(client, "owner")
    owner = SimpleNamespace(
        settings=settings, database=database, client=client, session=session,
        company=UUID(session["actor"]["company_id"]),
    )

    def sized_case(**values):
        return V10DemoCase(**values, source_byte_count=len(text.encode()))

    monkeypatch.setattr(workflow, "V10DemoCase", sized_case)
    return workflow.build_v10_demo(
        owner, monkeypatch, pin=fixtures.synthetic_mvp_v4_pin(monkeypatch)
    )


@pytest.mark.parametrize("direct", [None], indirect=True, ids=["analysis-only"])
def test_current_tenant_allows_analysis_but_disables_report_packages(direct):
    confirmation = v10_confirm(direct)
    options = {"task": "FULL_REPORT_ARTIFACT", "confirmed_contract_id": confirmation}
    ready = direct.client.get(direct.path + "/native-response-input", params=options)
    assert ready.status_code == 200 and not ready.json()["receive_available"]
    assert v10_send(direct, **options).status_code == 422
    assert len(direct.fake.calls) == 1


@pytest.mark.parametrize("direct", [fixtures.CSV, OTHER], indirect=True, ids=["maintenance", "new"])
def test_signed_in_owner_confirms_and_downloads_exact_original(direct):
    demo = direct
    ready = demo.client.get(demo.path + "/native-response-input").json()
    assert ready["receive_available"] and not demo.fake.calls
    assert v10_send(demo, explicit_demo_action=None).status_code == 503
    assert v10_send(demo, task="FULL_REPORT_ARTIFACT").status_code == 409
    assert not demo.fake.calls
    confirmed = v10_confirm(demo)
    options = {"task": "FULL_REPORT_ARTIFACT", "confirmed_contract_id": confirmed}
    assert v10_send(demo, **(options | {"confirmed_contract_id": str(uuid4())})).status_code == 409
    assert len(demo.fake.calls) == 1
    response = v10_send(demo, **options)
    assert response.status_code == 200, response.text
    output = response.json()["native_response"]["report_output"]
    assert output["v10_provenance"] == "OFFLINE_FIXTURE"
    assert output["content_verification"] == "PACKAGE_CHECKED"
    assert demo.fake.report_operation.source_byte_count == len(demo.source)
    contract = demo.fake.wire[0]["context"]["responseContract"]
    assert digest(contract) == demo.pin.analysis_schema_sha256
    assert all(item["context"]["caseFiles"][0]["sourceText"].encode() == demo.source
               for item in demo.fake.wire)
    assert demo.fake.wire[1]["context"]["confirmedRequirements"]
    url = demo.path + f"/outputs/{output['id']}/download"
    result = demo.client.get(url)
    assert result.status_code == 200 and result.content == demo.fake.data
    assert sha256(result.content).hexdigest() == output["sha256"]
    assert v10_send(demo, client=demo.build(), **options).json() == response.json()
    assert len(demo.fake.calls) == 5
    other = demo.build()
    other.cookies.clear()
    sign_in(other, "foreign")
    assert other.get(url).status_code in (403, 404)
    other.cookies.clear()
    assert other.get(url).status_code == 401


@pytest.mark.parametrize("who", ["foreign", "member", "owner"])
def test_other_tenant_role_or_session_cannot_dispatch(direct, who):
    client = direct.build()
    client.cookies.clear()
    actor = sign_in(client, who)
    response = client.post(direct.path + "/native-response-checks", headers=csrf(actor), json={
        **direct.payload, "command_key": str(uuid4()), "explicit_demo_action": True,
    })
    assert response.status_code in ({503} if who == "owner" else {403, 404})
    assert not direct.fake.calls


@pytest.mark.parametrize("fault", ["absent", "fallback", "deployment", "version", "disabled"])
def test_new_tenant_snapshot_cannot_reuse_an_approval(direct, fault):
    with direct.database.session() as db:
        profile = current_settings(db, direct.config.company_id).settings.provider_profile
        changes = {"fallback": {"agent_version": None}, "version": {"agent_version": "7"},
                   "deployment": {"model_or_deployment": "other"}}
        changed = None if fault == "absent" else profile.model_copy(update=changes.get(fault, {}))
        if fault == "absent":
            policy = current_settings(db, direct.config.company_id).settings
            with pytest.raises(ValidationError, match="explicit qualified provider profile"):
                type(policy).model_validate(
                    policy.model_dump(by_alias=True) | {"provider_profile": None}
                )
        runtime.new_settings(db, direct.config.company_id, {
            "provider_profile": changed,
            "automatic_generation_enabled": fault not in ("absent", "disabled"),
        })
        fresh = current_settings(db, direct.config.company_id)
    assert v10_send(direct).status_code == 409
    assert v10_send(direct, expected_settings_id=str(fresh.id)).status_code in (422, 503)
    assert not direct.fake.calls


def test_concurrent_owner_actions_only_dispatch_once(direct):
    clients = [direct.client, direct.build()]
    with ThreadPoolExecutor(2) as pool:
        pending = [pool.submit(v10_send, direct, client=c) for c in clients]
        operations = [future.result(timeout=30).json()["native_response"] for future in pending]
    assert operations[0]["operation_id"] == operations[1]["operation_id"]
    assert len(direct.fake.calls) == 1


def test_tenant_settings_changed_after_confirmation_prevent_generation(direct):
    confirmation = v10_confirm(direct)
    with direct.database.session() as db:
        runtime.new_settings(db, direct.config.company_id, {"automatic_generation_enabled": False})
        settings = current_settings(db, direct.config.company_id)
    options = {"task": "FULL_REPORT_ARTIFACT", "confirmed_contract_id": confirmation}
    assert v10_send(direct, **options).status_code == 409
    assert v10_send(direct, expected_settings_id=str(settings.id), **options).status_code == 409
    assert len(direct.fake.calls) == 1


@pytest.mark.parametrize("fault", ["writer", "origin", "withdrawn", "substitution"])
def test_no_download_after_lost_file_authority_or_content_change(direct, monkeypatch, fault):
    confirmation = v10_confirm(direct)
    if fault == "origin":
        direct.fake.unknown_origin = True
    elif fault == "withdrawn":
        direct.fake.revoke_before_content = True
    else:
        read = V10DemoExchange.read_report

        def after_read(exchange, *args, **kwargs):
            original = read(exchange, *args, **kwargs)
            if fault == "writer":
                direct.fake.writer = False
            else:
                changed = original.content + b"changed"
                original = replace(original, content=changed, digest=sha256(changed).hexdigest())
            return original

        monkeypatch.setattr(V10DemoExchange, "read_report", after_read)
    response = v10_send(direct, task="FULL_REPORT_ARTIFACT",
                        confirmed_contract_id=confirmation)
    assert response.status_code in (200, 409, 422)
    if response.status_code == 200:
        assert response.json()["native_response"]["report_output"] is None
    listing = direct.client.get(direct.path + "/outputs?page=1").json()
    assert not listing["current_report_available"] and not listing["items"]
    assert len(direct.fake.wire) == 2
