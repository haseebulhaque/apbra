"""Offline protocol and isolation checks. Live acceptance is a separate browser exercise."""

import asyncio
import copy
import json
from uuid import uuid4

import pytest
import test_foundry_v10_report_transport as fixtures
from conftest import csrf, sign_in
from fastapi.testclient import TestClient

from apbra_api import tenant_report_session as reports
from apbra_api.api import EvidenceService, create_app


@pytest.fixture
def pin(monkeypatch):
    return fixtures.synthetic_mvp_v4_pin(monkeypatch)


def result(pin):
    ref = {"type": "agent_reference", "version": pin.agent_version, "name": pin.agent_name}
    return {
        "id": "newresponse",
        "object": "response",
        "agent_reference": ref,
        "status": "completed",
        "output": [
            {"type": "reasoning", "id": "opaque"},
            *[
                {
                    "type": "code_interpreter_call",
                    "id": "run" + str(i),
                    "container_id": "same",
                    "status": status,
                }
                for i, status in enumerate(["failed", "completed", "completed"])
            ],
            {
                "id": "assistant1",
                "role": "assistant",
                "type": "message",
                "status": "completed",
                "response_id": "newresponse",
                "agent_reference": ref,
                "content": [
                    {
                        "type": "output_text",
                        "text": "See the attached project.",
                        "annotations": [
                            {
                                "type": "container_file_citation",
                                "container_id": "same",
                                "file_id": "f1",
                                "filename": "work.zip",
                            }
                        ],
                    }
                ],
            },
        ],
    }


def test_completed_reply_preserves_agent_text_and_native_file(pin):
    raw = result(pin)
    expected = copy.deepcopy(raw)
    assert reports.read_reply(raw, pin, True) == (
        "newresponse",
        "See the attached project.",
        ("same", "f1", "work.zip"),
    )
    assert raw == expected
    with pytest.raises(reports.ReportError):
        reports.read_reply(raw, pin, False)


@pytest.mark.parametrize(
    "change",
    [
        "version",
        "agent",
        "previous",
        "wrong_response",
        "incomplete",
        "stored",
        "mixed",
        "wrong_container",
        "ambiguous",
        "bad_name",
        "bad_id",
        "repeated_item",
        "unfinished",
    ],
)
def test_another_request_session_or_file_cannot_take_over(pin, change):
    raw = result(pin)
    message = raw["output"][-1]
    links = message["content"][0]["annotations"]
    if change == "version":
        raw["agent_reference"]["version"] = "2"
    if change == "agent":
        message["agent_reference"] = {"name": "another"}
    if change == "previous":
        raw["previous_response_id"] = "prior"
    if change == "wrong_response":
        message["response_id"] = "elsewhere"
    if change == "incomplete":
        raw["status"] = "incomplete"
    if change == "stored":
        raw["store"] = True
    if change == "mixed":
        raw["output"][1]["type"] = "mcp_call"
    if change == "wrong_container":
        links[0]["container_id"] = "notlinked"
    if change == "ambiguous":
        links.append({**links[0], "file_id": "f2"})
    if change == "bad_name":
        links[0]["filename"] = "../unknown.zip"
    if change == "bad_id":
        links[0]["file_id"] = "aa?arg=bb"
    if change == "repeated_item":
        message["id"] = "opaque"
    if change == "unfinished":
        for tool in raw["output"][1:-1]:
            tool["status"] = "in_progress"
    with pytest.raises(reports.ReportError):
        reports.read_reply(raw, pin, True)


def test_text_link_is_never_a_download(pin):
    raw = result(pin)
    message = raw["output"][-1]
    message["content"] = [{"type": "output_text", "text": "https://example.invalid/test.zip"}]
    assert reports.read_reply(raw, pin, True)[2] is None


def test_previous_turns_and_new_source_are_forwarded():
    request = uuid4()
    turn = reports.Turn(
        id=uuid4(),
        company=uuid4(),
        actor=uuid4(),
        request=request,
        request_version=uuid4(),
        action="review",
        message="Change the time grain",
        version=2,
    )
    prior = reports.Turn(
        id=uuid4(),
        actor=uuid4(),
        action="review",
        message="Initial request",
        version=1,
        context=2,
        state="saved",
        answer="Choose a time grain",
    )
    inputs = [{"sourceText": "period,value\nQ1,4"}]
    payload = json.loads(reports.build_prompt(turn, [prior], inputs, "Describe results"))["context"]
    assert payload["caseFiles"] == inputs
    assert payload["conversation"] == reports.transcript([prior])
    assert payload["requestId"] == str(request)
    assert payload["organisationId"] == str(turn.company)
    assert payload["userId"] == str(turn.actor)
    assert payload["generationId"] == str(turn.id)
    assert payload["generationId"] != payload["requestId"]


def test_isolated_history_private_and_restoration_uses_original(settings, database, pin):
    from uuid import UUID

    service = reports.Service(
        pin, lambda *_: False, lambda *_: pytest.fail("no dispatch"), lambda *_: None
    )
    reports.LocalSchema.metadata.create_all(database.engine)
    app = create_app(settings, database=database, tenant_reports=service)
    owner = TestClient(app)
    account = sign_in(owner)
    case = owner.post(
        "/api/cases",
        json={"request_text": "Check authorisation"},
        headers={**csrf(account), "Idempotency-Key": str(uuid4())},
    ).json()["case"]
    url = f"/api/cases/{case['id']}/report-session"
    first = owner.get(url).json()
    assert not first["connected"] and first["editable"] and first["turns"] == []
    data = dict(
        action="review",
        last=None,
        key=str(uuid4()),
        context=first["context"],
        settings_id=first["settings_id"],
    )
    blocked = owner.post(url, json=data)
    assert blocked.status_code == 401 and "CSRF_INVALID" in blocked.text
    assert owner.post(url, json=data, headers=csrf(account)).status_code == 409
    assert not owner.get(url).json()["turns"]
    ident = uuid4()
    payload = b"unchanged-private-bytes"
    with database.session() as s:
        s.add(
            reports.Turn(
                id=ident,
                company=UUID(first["company_id"]),
                member=uuid4(),
                actor=uuid4(),
                session=uuid4(),
                request=UUID(case["id"]),
                settings_id=UUID(first["settings_id"]),
                request_version=uuid4(),
                context=first["context"],
                action_key=uuid4(),
                sequence=1,
                version=1,
                action="generate",
                state="saved",
                message="first",
                answer="stored",
                source_hash="x",
                created_at=reports.datetime.now(reports.UTC),
                original=payload,
                filename="original.zip",
                size=len(payload),
                digest=reports.sha(payload),
            )
        )
    path = url + "/versions/" + str(ident)
    other = TestClient(app)
    sign_in(other, "member")
    for target in (url, path):
        assert TestClient(app).get(target).status_code == 401
        assert other.get(target).status_code == 404
    assert owner.get(path).content == payload
    assert "no-store" in owner.get(path).headers["Cache-Control"]
    data.update(action="restore", last=str(ident), selected=str(ident))
    assert (
        other.post(url, json=data, headers=csrf(other.get("/api/auth/session").json())).status_code
        == 404
    )
    restored = owner.post(url, json=data, headers=csrf(account))
    assert restored.status_code == 200
    versions = restored.json()["turns"]
    assert [v["version"] for v in versions] == [1, 2]
    assert versions[0]["sha256"] == versions[1]["sha256"] == reports.sha(payload)
    assert owner.get(url + "/versions/" + versions[-1]["id"]).content == payload
    assert owner.post(url, json=data, headers=csrf(account)).status_code == 409
    with database.session() as s:
        s.get(reports.Turn, ident).original = b"damaged"
    assert owner.get(path).status_code == 409
    owner.post("/api/auth/logout", headers=csrf(account))
    assert owner.get(path).status_code == 401


@pytest.mark.parametrize("change", ["good", "file_id", "path", "source", "container", "access"])
def test_read_only_cited_bytes_and_recheck_permissions(monkeypatch, pin, change):
    from time import time

    from apbra_api.model_provider import FoundryBearer

    log = []
    profile = fixtures.profile(pin)

    def request(client, method, url, bearer, remaining, limit, **options):
        log.append(method)
        if method == "POST":
            assert options["body"]["store"] is False
            assert options["body"]["agent_reference"]["version"] == pin.agent_version
            data = result(pin)
        else:
            assert url == pin.project_url + "/openai/v1/containers/same/files/f1"
            data = {
                "object": "container.file",
                "source": "assistant",
                "path": "/mnt/data/work.zip",
                "bytes": None,
                "container_id": "same",
                "id": "f1",
            }
            if change in ("path", "source"):
                data[change] = "other"
            if change == "file_id":
                data["id"] = "f2"
            if change == "container":
                data["container_id"] = "other"
        return 200, {}, json.dumps(data).encode()

    def read(url, bearer, remaining, deadline, size):
        assert size is None
        assert url == pin.project_url + "/openai/v1/containers/same/files/f1/content"
        log.append("original")
        return b"PK\x03\x04example"

    def check():
        if change == "access" and "GET" in log:
            raise reports.ProtectedResourceNotFound()

    monkeypatch.setattr(reports, "_wire", request)
    monkeypatch.setattr(reports, "_https_content", read)
    service = reports.Service(
        pin, lambda *_: True, lambda *_: FoundryBearer("unit", time() + 200), lambda *_: None
    )
    turn = reports.Turn(id=uuid4(), company=uuid4(), actor=uuid4(), action="generate")
    if change == "good":
        saved = reports.exchange(service, profile, turn, "request", check, lambda _: None)
        assert saved.content == b"PK\x03\x04example"
        assert log == ["POST", "GET", "original"]
    else:
        with pytest.raises(
            reports.ProtectedResourceNotFound if change == "access" else reports.ReportError
        ):
            reports.exchange(service, profile, turn, "request", check, lambda _: None)
        assert log == ["POST", "GET"]


def test_final_message_must_cite_a_preceding_completed_container(pin):
    raw = result(pin)
    final = copy.deepcopy(raw["output"][-1])
    final["id"] = "final"
    final["content"] = [{"type": "output_text", "text": "Not attached"}]
    raw["output"].append(final)
    assert reports.read_reply(raw, pin, True)[2] is None
    raw = result(pin)
    raw["output"].insert(0, raw["output"].pop())
    with pytest.raises(reports.ReportError):
        reports.read_reply(raw, pin, True)


@pytest.mark.parametrize("fault", ["none", "transfer", "revoked", "interrupted"])
def test_operation_lifecycle_with_offline_transport_only(
    settings, database, pin, monkeypatch, fault
):
    from datetime import timedelta
    from time import time
    from uuid import UUID

    from sqlalchemy import select

    from apbra_api.model_provider import FoundryBearer

    profile = fixtures.profile(pin)
    config = settings.model_copy(
        update={"qualified_provider_profiles_json": json.dumps([profile.model_dump()])}
    )

    class Meta:
        def ready(self, *args):
            return True

        def resolve(self, *args):
            pytest.fail("no external credentials")

    allowed = [True]
    dispatches = []

    def permit(*args):
        dispatches.append(args[3])
        return FoundryBearer("offline", time() + 300)

    service = reports.Service(pin, lambda *_: allowed[0], permit, lambda *_: None)
    reports.LocalSchema.metadata.create_all(database.engine)
    app = create_app(
        config, database=database, tenant_reports=service, foundry_metadata_credentials=Meta()
    )
    client = TestClient(app)
    user = sign_in(client)
    current = client.get("/api/tenant-settings").json()
    active = copy.deepcopy(current["settings"])
    active.update(provider_profile=profile.model_dump(), automatic_generation_enabled=True)
    update = client.put(
        "/api/tenant-settings",
        headers=csrf(user),
        json={"expected_version": current["version"], "settings": active},
    )
    assert update.status_code == 200
    case = client.post(
        "/api/cases",
        json={"request_text": "Inspect this private dataset"},
        headers={**csrf(user), "Idempotency-Key": str(uuid4())},
    ).json()["case"]
    base = "/api/cases/" + case["id"]
    # Keep a blocking upload off the event loop so concurrent reads can release locks.
    add = EvidenceService.add
    writes = []

    def observe_add(*args, **kwargs):
        with pytest.raises(RuntimeError, match="no running event loop"):
            asyncio.get_running_loop()
        writes.append(True)
        return add(*args, **kwargs)

    with monkeypatch.context() as upload:
        upload.setattr(EvidenceService, "add", observe_add)
        assert (
            client.post(
                base + "/evidence",
                headers={**csrf(user), "Content-Type": "application/octet-stream"},
                params={"filename": "cells.csv", "expected_context_version": 1},
                content=b"Column,Quantity\nA,1\nB,2\n",
            ).status_code
            == 200
        )
    assert writes == [True]
    url = base + "/report-session"

    def perform(action, expect=200):
        view = client.get(url).json()
        last = view["turns"][-1]["id"] if view["turns"] else None
        body = dict(
            action=action,
            last=last,
            key=str(uuid4()),
            context=view["context"],
            settings_id=view["settings_id"],
        )
        reply = client.post(url, headers=csrf(user), json=body)
        assert reply.status_code == expect
        return reply.json()

    def wire(client, method, url, bearer, remaining, limit, **options):
        if method == "POST":
            data = result(pin)
            if options["body"]["tool_choice"] == "none":
                data["output"] = [data["output"][-1]]
                data["id"] = data["output"][0]["response_id"] = "reviewresponse"
                data["output"][0]["content"] = [
                    dict(type="output_text", text="Summarise quantities")
                ]
        else:
            data = dict(
                object="container.file",
                id="f1",
                container_id="same",
                source="assistant",
                path="/mnt/data/work.zip",
            )
        return 200, {}, json.dumps(data).encode()

    def content(*args):
        if fault == "transfer":
            raise TimeoutError()
        if fault == "revoked":
            allowed[0] = False
        return b"PK\x03\x04opaque"

    monkeypatch.setattr(reports, "_wire", wire)
    monkeypatch.setattr(reports, "_https_content", content)
    perform("generate", 409)
    review = perform("review")
    assert review["turns"][0]["answer"] == "Summarise quantities"
    if fault == "interrupted":
        ident = UUID(review["turns"][0]["id"])
        with database.session() as db:
            t = db.get(reports.Turn, ident)
            t.state = "pending"
        perform("recover", 409)
        with database.session() as db:
            t = db.get(reports.Turn, ident)
            t.created_at -= timedelta(seconds=profile.time_budget_seconds + 2)
        assert perform("recover")["turns"][0]["status"] == "failed"
        perform("recover", 409)
        assert dispatches == ["review"]
        return
    perform("confirm")
    perform("generate", 200 if fault == "none" else 409)
    stored = client.get(url).json()["turns"][-1]
    assert dispatches == ["review", "generate"]
    assert stored["answer"] == "See the attached project."
    path = url + "/versions/" + stored["id"]
    with database.session() as db:
        row = db.scalar(select(reports.Turn).where(reports.Turn.id == UUID(stored["id"])))
        assert row.citation_hash and row.response_hash
        assert bool(row.original) == (fault == "none")
    if fault == "none":
        assert client.get(path).content == b"PK\x03\x04opaque"
        assert stored["status"] == "saved"
    else:
        assert client.get(path).status_code == 404
        assert stored["status"] == "failed"
        if fault == "transfer":
            perform("confirm")
            perform("generate", 409)
            assert client.get(url).json()["turns"][-1]["status"] == "failed"
