"""Exercise the saved-version transport using synthetic HTTP and the released private archive."""

import hashlib
import io
import json
import socket
import ssl
import time
from copy import deepcopy
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from threading import Event, Thread
from unittest.mock import Mock
from uuid import uuid4

import httpx
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from pydantic import BaseModel, ValidationError

from apbra_api import foundry_v10_report_transport as native_transport
from apbra_api.artifacts import ArtifactError, LocalArtifactStore, read_verified_artifact
from apbra_api.evidence import LocalEvidenceStore, parse_evidence
from apbra_api.foundry_artifacts import GeneratedFile
from apbra_api.foundry_v10_report_transport import (
    MvpV4Pin,
    V10CopyPin,
    V10Operation,
    V10ReportTransport,
    json_digest,
)
from apbra_api.model_provider import (
    NO_CONNECTED_KNOWLEDGE,
    FoundryAccess,
    FoundryAgentResponsesProvider,
    FoundryBearer,
    ProviderCallError,
    ProviderConfigurationError,
    ProviderProfile,
    ProviderRequest,
    requirement_analysis_schema,
)
from apbra_api.native_contracts import digest
from apbra_api.native_response_archive import NativeResponseArchive, NativeResponseScope

PROJECT = "https://synthetic.services.ai.azure.com/api/projects/demo"
AGENT = "synthetic-report-agent"
AGENT_REF = {"type": "agent_reference", "name": AGENT, "version": "10"}
ISOLATED_COPY = V10CopyPin(
    project_url="https://isolated.services.ai.azure.com/api/projects/copy",
    agent_name="synthetic-isolated-agent",
    agent_version="1",
    source_definition_sha256="4" * 64,
    definition_sha256="4" * 64,
)
FILE = GeneratedFile("cntr_demo", "cfile_demo", "report.pbip.zip")
CONTAINER_URL = f"{PROJECT}/openai/v1/containers/{FILE.container_id}"
FILE_URL = f"{CONTAINER_URL}/files/{FILE.file_id}"
REPORT_BYTES = b"\x00\xffOpaque synthetic file bytes; no claim of a compiled report.\n"
GOAL = "Show monthly synthetic completed work orders grouped by type."
CSV = (
    "month,work_order_type,completed\n"
    "2026-08,Electrical,4\n2026-08,Mechanical,7\n"
    "2026-09,Electrical,6\n2026-09,Mechanical,3\n"
    "2026-10,Electrical,5\n2026-10,Mechanical,8\n"
)
SOURCE_DIGEST = hashlib.sha256(CSV.encode()).hexdigest()


def synthetic_mvp_v4_pin(monkeypatch):
    project_url = "https://fixture.services.ai.azure.com/api/projects/mvp"
    monkeypatch.setattr(native_transport, "MVP_V4_PROJECT_SHA256",
                        hashlib.sha256(project_url.encode()).hexdigest())
    return MvpV4Pin(
        kind="MVP_V4", project_url=project_url, agent_name="apbra-report-builder",
        agent_version="4",
        deployment="apbra-gpt-54-mini", deployment_version="2026-03-17",
        deployment_sku="GlobalStandard", tool="code_interpreter", connected_knowledge=False,
        definition_sha256=native_transport.MVP_V4_DEFINITION_SHA256,
        analysis_schema_sha256=native_transport.MVP_V4_ANALYSIS_SHA256,
        report_design_schema_sha256=native_transport.MVP_V4_DESIGN_SHA256,
    )


def profile(pin=None):
    project, agent = (pin.project_url, pin.agent_name) if pin is not None else (PROJECT, AGENT)
    return ProviderProfile.model_validate(
        {
            "profile_id": "demo-profile",
            "configuration_id": pin.configuration_id if pin else "demo-configuration",
            "protocol": "FOUNDRY_AGENT_RESPONSES",
            "endpoint": f"{project}/agents/{agent}/endpoint/protocols/openai/responses",
            "agent_version": pin.agent_version if pin else None,
            "api_version": "v1",
            "model_or_deployment": pin.deployment if isinstance(pin, MvpV4Pin) else agent,
            "prompt_version": "test",
            "region": "australiaeast",
            "capabilities": {"structured_output": True, "vision": False},
            "max_calls_per_operation": 1,
            "retry_limit": 0,
            "max_input_characters": 200_000,
            "max_output_tokens": 8_000,
            "time_budget_seconds": 90,
            "request_timeout_seconds": 10,
        }
    )


class ReceiptIndex:
    def __init__(self):
        self.receipts = {}

    def commit(self, receipt):
        self.receipts[receipt.id] = receipt

    def load(self, scope, reference):
        receipt = self.receipts[reference]
        assert receipt.scope == scope
        return receipt


class Authority:
    """Stand in for the case-specific, durable admission owned by the signed-in host."""

    def __init__(self):
        self.active = True
        self.claimed = set()
        self.exclusive = True
        self.writer_checks = []

    def current(self, operation):
        return self.active

    def claim(self, operation):
        key = operation.scope.operation_id
        if not self.active or key in self.claimed:
            return False
        self.claimed.add(key)
        return True

    def exclusive_writer(self, operation, response_id, reference):
        self.writer_checks.append((operation, response_id, reference))
        return self.exclusive and self.current(operation)


def service_response(purpose):
    report = purpose == "FULL_REPORT_ARTIFACT"
    output = []
    annotations = []
    if report:
        output.append(
            {
                "type": "code_interpreter_call",
                "id": "call_package",
                "status": "completed",
                "container_id": FILE.container_id,
            }
        )
        annotations.append(
            {
                "type": "container_file_citation",
                "container_id": FILE.container_id,
                "file_id": FILE.file_id,
                "filename": FILE.filename,
                "start_index": 0,
                "end_index": 1,
            }
        )
    text = "An attached package." if report else '{"state":"NEEDS_CLARIFICATION"}'
    output.append(
        {
            "type": "message",
            "role": "assistant",
            "id": "msg_demo",
            "status": "completed",
            "content": [{"type": "output_text", "text": text, "annotations": annotations}],
        }
    )
    return {
        "object": "response",
        "id": "resp_demo",
        "status": "completed",
        "error": None,
        "incomplete_details": None,
        "agent_reference": AGENT_REF.copy(),
        "created_at": 101,
        "completed_at": 103,
        "output": output,
        "store": False,
    }


class Scenario:
    def __init__(self, tmp_path, purpose="FULL_REPORT_ARTIFACT", *, pin=None):
        self.profile = profile(pin)
        self.scope = NativeResponseScope(uuid4(), uuid4(), 1, uuid4())
        self.index = ReceiptIndex()
        self.archive = NativeResponseArchive(
            self.scope, LocalEvidenceStore(tmp_path, "test"), self.index
        )
        self.authority = Authority()
        self.send_bearer = Mock(return_value=FoundryBearer("synthetic-send", time.time() + 600))
        self.read_bearer = Mock(return_value=FoundryBearer("synthetic-read", time.time() + 600))
        self.send_access = FoundryAccess(
            self.scope.company_id,
            self.profile.profile_id,
            self.profile.configuration_id,
            self.send_bearer,
            NO_CONNECTED_KNOWLEDGE if isinstance(pin, MvpV4Pin) else "synthetic-knowledge",
            "NONE" if isinstance(pin, MvpV4Pin) else "TENANT_PRIVATE",
            agent_version=pin.agent_version if pin else "10",
        )
        self.read_access = replace(self.send_access, credential=self.read_bearer)
        source_id, version = uuid4(), uuid4()
        source = {
            "id": str(source_id),
            "requestVersionId": str(version),
            "filename": "synthetic-maintenance.csv",
            "mediaType": "text/csv",
            "transport": "INLINE_UTF8_SOURCE",
            "byteCount": len(CSV.encode()),
            "sourceText": CSV,
            "contentDigest": SOURCE_DIGEST,
        }
        context = {
            "dataStructure": parse_evidence(CSV.encode(), source["filename"]).observed_schema,
            "caseFiles": [source],
            "fileDelivery": {
                "sampled": False,
                "serviceFileUploaded": False,
                "processingVerified": False,
            },
            "generationPolicy": {"supportedTrendGrains": ["MONTH"]},
        }
        if purpose == "FULL_REPORT_ARTIFACT":
            task = "REPORT_DESIGN"
            context.update(
                confirmedRequirements={"objective": GOAL, "dataLabel": "Synthetic"},
                referenceMaterial=[],
                rendererCapabilities={"supportedTrendGrains": []},
            )
        else:
            task = "REQUIREMENT_ANALYSIS"
            context["fileDelivery"]["transport"] = "INLINE_UTF8_SOURCE"
            context.update(
                materialContext={"originalRequest": GOAL},
                priorAgentAnswers=[],
                clarificationState={},
                clarificationPolicy={},
            )
        self.request = ProviderRequest(
            task=task, system_prompt="", output_schema={}, context=context
        )
        self.operation = V10Operation(
            scope=self.scope,
            purpose=purpose,
            project_url=pin.project_url if pin else PROJECT,
            agent_name=pin.agent_name if pin else AGENT,
            profile_sha256=json_digest(self.profile.model_dump(mode="json")),
            context_sha256=json_digest(context),
            source_id=source_id,
            request_version_id=version,
            source_digest=SOURCE_DIGEST,
            knowledge_binding=self.send_access.knowledge_binding,
            knowledge_scope=self.send_access.knowledge_scope,
            goal=GOAL,
            output_filename=FILE.filename,
            trend_grains=("MONTH",),
            copy_pin=pin,
        )
        self.receiver = V10ReportTransport(self.operation, self.authority)
        self.response = service_response(purpose)
        if pin is not None:
            self.response["agent_reference"].update(name=pin.agent_name, version=pin.agent_version)
        self.container = {"object": "container", "id": FILE.container_id, "created_at": 101}
        self.file = {
            "object": "container.file",
            "id": FILE.file_id,
            "container_id": FILE.container_id,
            "created_at": 103,
            "source": "assistant",
            "path": f"/mnt/data/{FILE.filename}",
            "bytes": len(REPORT_BYTES),
        }
        self.requests = []
        self.service = httpx.MockTransport(self.handle)
        self.raw_response = None
        self.status = 200

    def handle(self, request):
        self.requests.append(request)
        url = str(request.url)
        base = f"{self.operation.project_url}/openai/v1"
        container = f"{base}/containers/{FILE.container_id}"
        file = f"{container}/files/{FILE.file_id}"
        if request.method == "POST":
            assert url == f"{base}/responses"
            assert request.headers["Authorization"] == "Bearer synthetic-send"
            data = self.raw_response if self.raw_response is not None else self.original()
            return httpx.Response(self.status, stream=httpx.ByteStream(data))
        assert request.method == "GET"
        assert request.headers["Authorization"] == "Bearer synthetic-read"
        if url == container:
            body = json.dumps(self.container).encode()
        elif url == file:
            body = json.dumps(self.file).encode()
        else:
            assert url == file + "/content"
            body = REPORT_BYTES
        return httpx.Response(200, stream=httpx.ByteStream(body))

    def original(self):
        return json.dumps(self.response, indent=2).encode()

    def send(self, **options):
        arguments = {
            "company_id": self.scope.company_id,
            "case_id": self.scope.case_id,
            "context_version": self.scope.context_version,
            "archive": self.archive,
            "image_parts": (),
            "file_parts": (),
            "transport": self.service,
        }
        arguments.update(options)
        return self.receiver(self.profile, self.send_access, self.request, **arguments)

    def read(self, receipt_id, **options):
        arguments = {"receipt_id": receipt_id, "archive": self.archive, "transport": self.service}
        arguments.update(options)
        return self.receiver.read_report(self.profile, self.read_access, **arguments)

    def rebind(self):
        self.operation = replace(self.operation, context_sha256=json_digest(self.request.context))
        self.receiver = V10ReportTransport(self.operation, self.authority)


@pytest.mark.parametrize("purpose", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
@pytest.mark.parametrize("pin", [None, ISOLATED_COPY, "v4"],
                         ids=["saved-v10", "isolated-copy", "mvp-v4"])
def test_exact_project_request_sends_complete_admitted_input_once(
    tmp_path, purpose, pin, monkeypatch,
):
    pin = synthetic_mvp_v4_pin(monkeypatch) if pin == "v4" else pin
    run = Scenario(tmp_path, purpose, pin=pin)
    result = run.send()
    assert result.status == "RECEIVED" and result.provider_status == "completed"
    assert run.archive.read(result.receipt.id) == run.original()
    assert result.receipt.digest == hashlib.sha256(run.original()).hexdigest()
    assert len(run.requests) == 1
    body = json.loads(run.requests[0].content)
    assert body["agent_reference"] == {
        "type": "agent_reference", "name": run.operation.agent_name,
        "version": run.operation.agent_version,
    }
    assert body["store"] is False and body["stream"] is False
    assert body["max_output_tokens"] == 8_000
    assert not (
        {"tools", "instructions", "model", "previous_response_id", "conversation"} & body.keys()
    )
    assert len(body["input"]) == 1 and body["input"][0]["role"] == "user"
    message = json.loads(body["input"][0]["content"])
    assert message["context"]["caseFiles"] == run.request.context["caseFiles"]
    assert message["context"]["caseFiles"][0]["sourceText"].encode() == CSV.encode()
    assert GOAL in body["input"][0]["content"]
    assert str(run.scope.operation_id) not in body["input"][0]["content"]
    if purpose == "REQUIREMENT_ANALYSIS":
        assert body["tool_choice"] == "none"
        assert message["context"]["responseContract"] == requirement_analysis_schema(("MONTH",))
    else:
        assert body["tool_choice"] == {"type": "code_interpreter"}
        assert body["max_tool_calls"] == 2
        assert (
            message["context"]["confirmedRequirements"]
            == run.request.context["confirmedRequirements"]
        )
    with pytest.raises(ProviderCallError):
        run.send()
    assert len(run.requests) == 1
    run.send_bearer.assert_called_once_with()
    run.read_bearer.assert_not_called()


@pytest.mark.parametrize("change", [
    {"agent_version": None}, {"agent_version": "10"}, {"agent_version": "2"},
    {"configuration_id": "different-definition"},
    {"endpoint": "https://synthetic.services.ai.azure.com/api/projects/demo/agents/"
                 "synthetic-isolated-agent/endpoint/protocols/openai/responses"},
    {"endpoint": "https://isolated.services.ai.azure.com/api/projects/copy/agents/"
                 "synthetic-report-agent/endpoint/protocols/openai/responses"},
])
def test_copy_route_rejects_other_profile_before_claim_or_credential(tmp_path, change):
    run = Scenario(tmp_path, pin=ISOLATED_COPY)
    run.profile = run.profile.model_copy(update=change)
    run.send_access = replace(run.send_access, configuration_id=run.profile.configuration_id)
    run.operation = replace(run.operation, profile_sha256=json_digest(run.profile.model_dump(
        mode="json",
    )))
    run.receiver = V10ReportTransport(run.operation, run.authority)
    with pytest.raises(ProviderCallError):
        run.send()
    assert not run.authority.claimed and not run.requests
    run.send_bearer.assert_not_called()


@pytest.mark.parametrize("change", [
    {"agent_version": None}, {"agent_version": "10"}, {"configuration_id": "other-definition"},
])
def test_copy_read_access_rejects_other_version_or_definition(tmp_path, change):
    run = Scenario(tmp_path, pin=ISOLATED_COPY)
    result = run.send()
    run.read_access = replace(run.read_access, **change)
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    run.read_bearer.assert_not_called()
    assert [request.method for request in run.requests] == ["POST"]


@pytest.mark.parametrize("attestation", ["same-response", "old-root", "wrong-response", "implicit"])
def test_copy_uses_actual_service_version_for_original_file(tmp_path, attestation):
    run = Scenario(tmp_path, pin=ISOLATED_COPY)
    expected = run.response["agent_reference"]
    assert expected["version"] == "1"
    run.response["agent_reference"] = None
    for item in run.response["output"]:
        item.update(agent_reference=expected.copy(), response_id=run.response["id"])
    if attestation == "old-root":
        run.response["agent_reference"] = dict(expected, version="10")
    elif attestation == "wrong-response":
        run.response["output"][-1]["response_id"] = "resp_other"
    elif attestation == "implicit":
        run.response["output"][-1]["agent_reference"].pop("version")
    result = run.send()
    assert run.archive.read(result.receipt.id) == run.original()
    if attestation == "same-response":
        assert result.provider_status == "completed"
        assert run.read(result.receipt.id).content == REPORT_BYTES
        assert [request.url.host for request in run.requests] == [
            "isolated.services.ai.azure.com",
        ] * 4
    else:
        assert result.provider_status == "UNKNOWN"
        with pytest.raises(ProviderCallError):
            run.read(result.receipt.id)
        run.read_bearer.assert_not_called()
        assert len(run.requests) == 1


@pytest.mark.parametrize("carrier", ["message", "output_message"])
@pytest.mark.parametrize("root_attests", [True, False])
def test_unique_report_is_bound_to_actual_receipt_and_returned_bytes(
    tmp_path, carrier, root_attests
):
    run = Scenario(tmp_path)
    output = run.response["output"]
    output.insert(0, dict(output[0], id="call_prepare"))
    output[-1]["type"] = carrier
    annotations = output[-1]["content"][0]["annotations"]
    annotations.append(deepcopy(annotations[0]))
    if not root_attests:
        run.response["agent_reference"] = None
        for item in output:
            item.update(agent_reference=AGENT_REF.copy(), response_id=run.response["id"])
    result = run.send()
    artifact = run.read(result.receipt.id)
    assert artifact.content == REPORT_BYTES
    assert artifact.digest == hashlib.sha256(REPORT_BYTES).hexdigest()
    assert artifact.receipt_id == result.receipt.id and artifact.reference == FILE
    assert artifact.response_id == run.response["id"]
    assert run.archive.read(result.receipt.id) == run.original()
    assert [str(r.url) for r in run.requests[1:]] == [
        CONTAINER_URL,
        FILE_URL,
        FILE_URL + "/content",
    ]
    assert (run.operation, run.response["id"], FILE) in run.authority.writer_checks
    run.send_bearer.assert_called_once_with()
    assert run.read_bearer.called


@pytest.mark.parametrize(
    "defect",
    [
        "revoked",
        "wrong_case",
        "wrong_org",
        "stale_context",
        "wrong_version",
        "foreign_send_access",
        "foreign_knowledge",
        "image",
        "file",
        "foreign_project",
        "foreign_agent",
        "profile_change",
        "context_change",
        "changed_csv",
        "source_digest",
        "source_version",
        "source_id",
        "duplicate_source",
        "sampled",
        "unconfirmed",
        "wrong_stage",
    ],
)
def test_reject_before_claim_bearer_or_network(tmp_path, defect):
    run = Scenario(tmp_path)
    options = {}
    if defect == "revoked":
        run.authority.active = False
    elif defect in {"wrong_case", "wrong_org", "stale_context"}:
        options[
            {
                "wrong_case": "case_id",
                "wrong_org": "company_id",
                "stale_context": "context_version",
            }[defect]
        ] = 2 if defect == "stale_context" else uuid4()
    elif defect in {"wrong_version", "foreign_send_access"}:
        key = "agent_version" if defect == "wrong_version" else "company_id"
        run.send_access = replace(
            run.send_access, **{key: "7" if defect == "wrong_version" else uuid4()}
        )
    elif defect == "foreign_knowledge":
        run.send_access = replace(run.send_access, knowledge_binding="other-knowledge")
    elif defect in {"image", "file"}:
        options["image_parts" if defect == "image" else "file_parts"] = [{"type": "input_text"}]
    elif defect in {"foreign_project", "foreign_agent"}:
        changed = (
            {"project_url": PROJECT + "-other"}
            if defect == "foreign_project"
            else {"agent_name": AGENT + "-other"}
        )
        run.operation = replace(run.operation, **changed)
        run.receiver = V10ReportTransport(run.operation, run.authority)
    elif defect == "profile_change":
        run.profile = run.profile.model_copy(update={"prompt_version": "changed"})
    elif defect == "context_change":
        run.request.context["confirmedRequirements"]["objective"] = "Another business request"
    elif defect == "wrong_stage":
        run.request = replace(run.request, task="REQUIREMENT_ANALYSIS")
    else:
        context = run.request.context
        source = context["caseFiles"][0]
        if defect == "changed_csv":
            source["sourceText"] = CSV.replace("Mechanical,8", "Mechanical,9")
        elif defect == "source_digest":
            source["contentDigest"] = "0" * 64
        elif defect == "source_version":
            source["requestVersionId"] = str(uuid4())
        elif defect == "source_id":
            source["id"] = str(uuid4())
        elif defect == "duplicate_source":
            context["caseFiles"].append(deepcopy(source))
        elif defect == "sampled":
            context["fileDelivery"]["sampled"] = True
        elif defect == "unconfirmed":
            context["confirmedRequirements"] = {}
        # Even a current snapshot digest cannot authorise an out-of-scope data source.
        run.rebind()
    with pytest.raises(ProviderCallError):
        run.send(**options)
    assert not run.authority.claimed and not run.requests
    run.send_bearer.assert_not_called()


@pytest.mark.parametrize(
    "fault",
    [
        "wrong_version",
        "missing_reference",
        "unattributed",
        "foreign_item",
        "foreign_response",
        "wrong_role",
        "tool_failed",
        "no_interpreter",
        "citation_before_producer",
        "other_tool",
        "duplicate_output_id",
        "wrong_container",
        "ambiguous_file",
        "competing_zip",
        "renamed_primary_id",
        "model_link",
        "multiple_containers",
        "reused_context",
        "too_many_tool_calls",
        "duplicate_json_keys",
    ],
)
def test_ambiguous_or_failed_provenance_retained_without_file_access(tmp_path, fault):
    run = Scenario(tmp_path)
    response = run.response
    output = response["output"]
    call, message = output
    part = message["content"][0]
    citation = part["annotations"][0]
    if fault == "wrong_version":
        response["agent_reference"]["version"] = "7"
    elif fault == "missing_reference":
        del response["agent_reference"]
        for item in output:
            item.update(agent_reference=AGENT_REF.copy(), response_id=response["id"])
    elif fault == "unattributed":
        response["agent_reference"] = None
    elif fault == "foreign_item":
        call["agent_reference"] = dict(AGENT_REF, name="foreign-agent")
    elif fault == "foreign_response":
        message["response_id"] = "resp_different"
    elif fault == "wrong_role":
        message["role"] = "user"
    elif fault == "tool_failed":
        call["status"] = "failed"
    elif fault == "no_interpreter":
        output.remove(call)
    elif fault == "citation_before_producer":
        response["output"] = [message, call]
    elif fault == "other_tool":
        output.insert(0, {"type": "file_search_call", "id": "search_other", "status": "completed"})
    elif fault == "duplicate_output_id":
        message["id"] = call["id"]
    elif fault == "wrong_container":
        citation["container_id"] = "cntr_other"
    elif fault == "ambiguous_file":
        part["annotations"].append(dict(citation, file_id="cfile_other"))
    elif fault == "competing_zip":
        part["annotations"].append(dict(citation, file_id="cfile_two", filename="two.pbip.zip"))
    elif fault == "renamed_primary_id":
        part["annotations"].append(dict(citation, filename="overview.png"))
    elif fault == "model_link":
        part.update(text=f"Report from {FILE_URL}/content", annotations=[])
    elif fault == "multiple_containers":
        output.insert(0, dict(call, id="call_other", container_id="cntr_other"))
    elif fault == "reused_context":
        response["previous_response_id"] = "resp_previous"
    elif fault == "too_many_tool_calls":
        output[0:0] = [dict(call, id="call_prepare"), dict(call, id="call_again")]
    elif fault == "duplicate_json_keys":
        run.raw_response = run.original().replace(
            b'"version": "10"', b'"version": "7", "version": "10"'
        )
    data = run.raw_response or run.original()
    result = run.send()
    assert result.status == "RECEIVED" and run.archive.read(result.receipt.id) == data
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1
    run.read_bearer.assert_not_called()


@pytest.mark.parametrize(
    "defect",
    [
        "authority",
        "writer",
        "foreign_reader",
        "wrong_version",
        "other_receipt",
        "wrong_operation",
        "different_credential_scope",
    ],
)
def test_case_receipt_and_current_read_authority_precede_metadata(tmp_path, defect):
    run = Scenario(tmp_path)
    result = run.send()
    receipt_id, archive = result.receipt.id, run.archive
    if defect == "authority":
        run.authority.active = False
    elif defect == "writer":
        run.authority.exclusive = False
    elif defect == "foreign_reader":
        run.read_access = replace(run.read_access, company_id=uuid4())
    elif defect == "wrong_version":
        run.read_access = replace(run.read_access, agent_version="7")
    elif defect == "other_receipt":
        receipt_id = uuid4()
    elif defect == "wrong_operation":
        archive = NativeResponseArchive(
            replace(run.scope, operation_id=uuid4()),
            LocalEvidenceStore(tmp_path, "test"),
            run.index,
        )
    elif defect == "different_credential_scope":
        run.read_access = replace(run.read_access, configuration_id="other-config")
    with pytest.raises(ProviderCallError):
        run.read(receipt_id, archive=archive)
    assert len(run.requests) == 1
    run.read_bearer.assert_not_called()


@pytest.mark.parametrize(
    "record,key,value",
    [
        ("container", "created_at", 100),
        ("container", "id", "other"),
        ("file", "id", "other"),
        ("file", "container_id", "other"),
        ("file", "source", "user"),
        ("file", "object", "file"),
        ("file", "created_at", 104),
        ("file", "created_at", True),
        ("file", "path", "/mnt/data/other.pbip.zip"),
        ("file", "bytes", 0),
        ("file", "bytes", 25_000_001),
    ],
)
def test_metadata_mismatch_prevents_content_read(tmp_path, record, key, value):
    run = Scenario(tmp_path)
    result = run.send()
    getattr(run, record)[key] = value
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    urls = [str(r.url) for r in run.requests[1:]]
    assert CONTAINER_URL in urls and FILE_URL + "/content" not in urls


def test_content_length_must_match_verified_file_metadata(tmp_path):
    run = Scenario(tmp_path)
    result = run.send()
    run.file["bytes"] += 1
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert str(run.requests[-1].url) == FILE_URL + "/content"
    assert run.archive.read(result.receipt.id) == run.original()


@pytest.mark.parametrize("status", [302, 403, 429, 500])
def test_service_errors_retain_exact_receipt_and_never_redirect_or_resend(tmp_path, status):
    run = Scenario(tmp_path)
    run.raw_response = b' {"error":{"code":"Synthetic"}}\n'

    def error_response(request):
        run.requests.append(request)
        return httpx.Response(
            status,
            headers={"Location": "https://elsewhere.invalid/private"},
            stream=httpx.ByteStream(run.raw_response),
        )

    run.service = httpx.MockTransport(error_response)
    result = run.send()
    assert result.status == "HTTP_ERROR" and result.http_status == status
    assert run.archive.read(result.receipt.id) == run.raw_response
    with pytest.raises(ProviderCallError):
        run.send()
    assert len(run.requests) == 1


@pytest.mark.parametrize("reason", ["timeout", "credential", "oversized"])
def test_uncertain_or_failed_admission_is_spent(tmp_path, reason):
    run = Scenario(tmp_path)

    def send_once(request):
        run.requests.append(request)
        if reason == "timeout":
            raise httpx.ReadTimeout("synthetic read failure", request=request)
        return httpx.Response(200, stream=httpx.ByteStream(b"x" * 4_000_001))

    run.service = httpx.MockTransport(send_once)
    if reason == "credential":
        run.send_bearer.side_effect = RuntimeError("synthetic private diagnostic")
    with pytest.raises(ProviderCallError) as failure:
        run.send()
    assert "synthetic private diagnostic" not in str(failure.value)
    # Re-instantiating the transport cannot replenish a claimed durable opportunity.
    run.receiver = V10ReportTransport(run.operation, run.authority)
    with pytest.raises(ProviderCallError):
        run.send()
    assert len(run.requests) == (0 if reason == "credential" else 1)
    run.send_bearer.assert_called_once_with()


def test_authority_lost_after_metadata_stops_before_content(tmp_path):
    run = Scenario(tmp_path)
    result = run.send()

    def lose_access(request):
        response = run.handle(request)
        if str(request.url) == FILE_URL:
            run.authority.active = False
        return response

    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id, transport=httpx.MockTransport(lose_access))
    assert [str(r.url) for r in run.requests[1:]] == [CONTAINER_URL, FILE_URL]


def test_expired_original_deadline_cannot_be_renewed_by_read_report(tmp_path, monkeypatch):
    run = Scenario(tmp_path)
    instant = [time.monotonic()]
    monkeypatch.setattr(time, "monotonic", lambda: instant[0])
    result = run.send()
    instant[0] += run.profile.time_budget_seconds + 1
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1
    run.read_bearer.assert_not_called()


def test_tool_free_analysis_retains_unapproved_tool_attempt_without_qualifying(tmp_path):
    run = Scenario(tmp_path, "REQUIREMENT_ANALYSIS")
    run.response["output"].insert(0, service_response("FULL_REPORT_ARTIFACT")["output"][0])
    result = run.send()
    assert result.status == "RECEIVED" and result.provider_status != "completed"
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1


def test_snapshot_digest_is_compatible_with_host_canonical_json():
    value = {"z": 1, "a": "café"}
    assert json_digest(value) == digest(value)


@pytest.mark.parametrize("approved,presented", [
    ("TENANT_PRIVATE", "SHARED_STANDARDS"), ("SHARED_STANDARDS", "TENANT_PRIVATE"),
])
def test_knowledge_scope_cannot_change_in_either_direction(tmp_path, approved, presented):
    run = Scenario(tmp_path)
    run.operation = replace(run.operation, knowledge_scope=approved)
    run.receiver = V10ReportTransport(run.operation, run.authority)
    run.send_access = replace(run.send_access, knowledge_scope=presented)
    with pytest.raises(ProviderCallError):
        run.send()
    assert not run.authority.claimed and not run.requests
    run.send_bearer.assert_not_called()


@pytest.mark.parametrize("field,cap", [
    ("max_tool_calls", 9), ("max_tool_calls", None), ("max_tool_calls", True),
    ("max_output_tokens", 16_000), ("max_output_tokens", None),
])
def test_contradictory_service_limits_withhold_file_authority(tmp_path, field, cap):
    run = Scenario(tmp_path)
    run.response[field] = cap
    result = run.send()
    assert result.provider_status == "UNKNOWN"
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1


def test_configuration_changed_while_obtaining_read_credential(tmp_path):
    run = Scenario(tmp_path)
    result = run.send()

    def changed():
        run.profile.endpoint = run.profile.endpoint.replace("/demo/", "/other/")
        return FoundryBearer("synthetic-read", time.time() + 600)

    run.read_bearer.side_effect = changed
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1


@pytest.mark.parametrize(
    "headers",
    [
        {"Content-Encoding": "gzip"},
        {"Content-Length": "999"},
        {"Content-Length": "invalid"},
    ],
)
def test_truncated_or_encoded_envelope_consumes_the_single_dispatch(tmp_path, headers):
    run = Scenario(tmp_path)

    def broken_response(request):
        run.requests.append(request)
        return httpx.Response(200, headers=headers, stream=httpx.ByteStream(b"{}"))

    with pytest.raises(ProviderCallError):
        run.send(transport=httpx.MockTransport(broken_response))
    with pytest.raises(ProviderCallError):
        run.send()
    assert len(run.requests) == 1 and not run.index.receipts


def test_failed_archive_retains_consumed_admission(tmp_path, monkeypatch):
    run = Scenario(tmp_path)
    failure = Mock(side_effect=RuntimeError("private storage internals"))
    monkeypatch.setattr(run.index, "commit", failure)
    with pytest.raises(ProviderCallError) as error:
        run.send()
    assert "private storage" not in str(error.value)
    with pytest.raises(ProviderCallError):
        run.send()
    assert len(run.requests) == 1 and not run.index.receipts


@pytest.mark.parametrize("phase", ["metadata", "content"])
def test_read_redirect_never_forwards_bearer(tmp_path, phase):
    run = Scenario(tmp_path)
    result = run.send()
    target = CONTAINER_URL if phase == "metadata" else FILE_URL + "/content"

    def redirect(request):
        if str(request.url) != target:
            return run.handle(request)
        run.requests.append(request)
        return httpx.Response(
            307,
            headers={"Location": "https://elsewhere.invalid/bytes"},
            stream=httpx.ByteStream(b"redirect"),
        )

    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id, transport=httpx.MockTransport(redirect))
    assert str(run.requests[-1].url) == target
    assert all(str(r.url).startswith(PROJECT + "/") for r in run.requests)
    assert run.archive.read(result.receipt.id) == run.original()


@pytest.mark.parametrize("fault", ["expired", "wrong_audience", "send_credential"])
def test_file_read_must_use_its_own_current_authority(tmp_path, fault):
    run = Scenario(tmp_path)
    result = run.send()
    if fault == "expired":
        run.read_bearer.return_value = FoundryBearer("synthetic-read", time.time() - 1)
    elif fault == "wrong_audience":
        run.read_bearer.return_value = FoundryBearer(
            "synthetic-read", time.time() + 600, audience="https://unrelated.invalid"
        )
    else:
        run.read_access = run.send_access
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1
    run.send_bearer.assert_called_once_with()


def test_file_read_rechecks_deadline_after_last_chunk(tmp_path, monkeypatch):
    run = Scenario(tmp_path)
    instant = [time.monotonic()]
    monkeypatch.setattr(time, "monotonic", lambda: instant[0])
    result = run.send()

    class ExpiresOnCompletion(httpx.SyncByteStream):
        def __iter__(self):
            yield REPORT_BYTES
            instant[0] += run.profile.time_budget_seconds + 1

    def service(request):
        if str(request.url) == FILE_URL + "/content":
            run.requests.append(request)
            return httpx.Response(200, stream=ExpiresOnCompletion())
        return run.handle(request)

    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id, transport=httpx.MockTransport(service))
    assert str(run.requests[-1].url) == FILE_URL + "/content"
    assert run.archive.read(result.receipt.id) == run.original()


def test_supporting_image_citation_selects_only_the_intended_package(tmp_path):
    run = Scenario(tmp_path)
    annotations = run.response["output"][-1]["content"][0]["annotations"]
    annotations.insert(0, dict(annotations[0], file_id="cfile_preview", filename="preview.png"))
    result = run.send()
    artifact = run.read(result.receipt.id)
    assert artifact.reference == FILE and artifact.content == REPORT_BYTES
    assert [str(request.url) for request in run.requests[1:]] == [
        CONTAINER_URL,
        FILE_URL,
        FILE_URL + "/content",
    ]


CATALOGUE_LABEL = "synthetic_saved_server"
SAVED_DEFINITION = {"tools": [
    {"type": "code_interpreter", "container": {"type": "auto"}},
    {"type": "mcp", "server_label": CATALOGUE_LABEL},
]}
CATALOGUE_PIN = V10CopyPin.model_validate({
    **ISOLATED_COPY.model_dump(),
    "source_definition_sha256": digest(SAVED_DEFINITION),
    "definition_sha256": digest(SAVED_DEFINITION),
}).admit_catalogue(SAVED_DEFINITION, deepcopy(SAVED_DEFINITION))


def catalogue_item(run):
    return {"type": "mcp_list_tools", "id": "catalogue_test",
            "server_label": CATALOGUE_LABEL, "tools": [
                {"name": "synthetic_description", "input_schema": {"type": "object"}},
            ], "agent_reference": run.response["agent_reference"].copy(),
            "response_id": run.response["id"]}


def test_catalogue_pin_preserves_legacy_nested_bytes_and_binds_label():
    class Outer(BaseModel):
        pin: V10CopyPin

    old_fields = {
        "project_url": "https://isolated.services.ai.azure.com/api/projects/copy",
        "agent_name": "synthetic-isolated-agent", "agent_version": "1",
        "source_definition_sha256": "4" * 64, "definition_sha256": "4" * 64,
    }
    assert json.loads(Outer(pin=ISOLATED_COPY).model_dump_json()) == {"pin": old_fields}
    assert ISOLATED_COPY.sha256 == digest(old_fields)
    label_digest = hashlib.sha256(CATALOGUE_LABEL.encode()).hexdigest()
    assert CATALOGUE_PIN.catalogue_label_sha256 == label_digest
    encoded = Outer(pin=CATALOGUE_PIN).model_dump_json()
    assert Outer.model_validate_json(encoded).pin == CATALOGUE_PIN
    assert CATALOGUE_PIN.sha256 != digest(
        CATALOGUE_PIN.model_dump(exclude={"catalogue_label_sha256"})
    )


@pytest.mark.parametrize("fault", ["changed_source", "changed_copy", "missing", "blank",
                                   "duplicate", "malformed"])
def test_catalogue_admission_requires_both_pinned_saved_definitions(fault):
    source, copied = deepcopy(SAVED_DEFINITION), deepcopy(SAVED_DEFINITION)
    if fault == "changed_source":
        source["instructions"] = "changed"
    elif fault == "changed_copy":
        copied["instructions"] = "changed"
    elif fault == "missing":
        copied["tools"].pop()
    elif fault == "blank":
        copied["tools"][-1]["server_label"] = " "
    elif fault == "duplicate":
        copied["tools"].append(deepcopy(copied["tools"][-1]))
    else:
        copied["tools"] = [None]
    if fault in {"changed_source", "changed_copy"}:
        pin = CATALOGUE_PIN
    else:
        source = deepcopy(copied)
        pin = ISOLATED_COPY.model_copy(update={
            "source_definition_sha256": digest(source), "definition_sha256": digest(copied),
        })
    with pytest.raises(ProviderCallError):
        pin.admit_catalogue(source, copied)


@pytest.mark.parametrize("purpose", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
def test_observed_statusless_catalogue_and_omitted_store_do_not_authorise_operations(
    tmp_path, purpose,
):
    run = Scenario(tmp_path, purpose, pin=CATALOGUE_PIN)
    run.response.pop("store")
    item = catalogue_item(run)
    item["tools"].extend([
        {"name": "documented_options", "input_schema": {"properties": {"command": {}}},
         "description": "metadata", "annotations": {"external_field": {"value": "opaque"}}},
        {"name": "nullable_options", "input_schema": {}, "description": None, "annotations": None},
    ])
    choice = "none" if purpose == "REQUIREMENT_ANALYSIS" else {"type": "code_interpreter"}
    run.response["tool_choice"] = choice
    run.response["output"].insert(0, item)
    result = run.send()
    assert result.provider_status == "completed"
    assert run.archive.read(result.receipt.id) == run.original()
    body = json.loads(run.requests[0].content)
    assert body["store"] is False and body["tool_choice"] == choice and "tools" not in body
    if purpose == "FULL_REPORT_ARTIFACT":
        assert run.read(result.receipt.id).content == REPORT_BYTES
    else:
        with pytest.raises(ProviderCallError):
            run.read(result.receipt.id)
        assert len(run.requests) == 1


@pytest.mark.parametrize("descriptor", [
    {}, {"input_schema": {}}, {"name": "test"}, {"name": 1, "input_schema": {}},
    {"name": "test", "input_schema": []}, {"name": "test", "input_schema": {}, "description": 1},
    {"name": "test", "input_schema": {}, "annotations": []},
    {"name": "test", "input_schema": {}, "arguments": {}},
    {"name": "test", "input_schema": {}, "output": "result"},
    {"name": "test", "input_schema": {}, "approval_request_id": "another"},
    {"name": "test", "input_schema": {}, "type": "mcp_call"},
])
def test_malformed_catalogue_descriptor_rejects_entire_response(tmp_path, descriptor):
    run = Scenario(tmp_path, pin=CATALOGUE_PIN)
    item = catalogue_item(run)
    item["tools"].append(descriptor)
    run.response["output"].insert(0, item)
    result = run.send()
    assert result.provider_status == "UNKNOWN"
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    assert len(run.requests) == 1 and run.read_bearer.call_count == 0


@pytest.mark.parametrize("fault", [
    "unpinned_copy", "shared_version", "wrong_label", "missing_label", "duplicate_catalogue",
    "duplicate_id", "missing_id", "missing_tools", "invalid_tool", "wrong_version",
    "wrong_response", "null_response", "error", "status", "arguments", "unknown",
    "mcp_call", "mcp_approval_request", "mcp_approval_response", "no_substantive_version",
    "catalogue_only", "citation_in_descriptor", "continuation",
])
@pytest.mark.parametrize("purpose", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
def test_unbound_catalogue_or_invocation_cannot_qualify_output(tmp_path, purpose, fault):
    pin = {"unpinned_copy": ISOLATED_COPY, "shared_version": None}.get(fault, CATALOGUE_PIN)
    run = Scenario(tmp_path, purpose, pin=pin)
    output = run.response["output"]
    item = catalogue_item(run)
    output.insert(0, item)
    if fault == "duplicate_catalogue":
        output.append(dict(item, id="other_catalogue"))
    elif fault == "duplicate_id":
        item["id"] = output[1]["id"]
    elif fault == "no_substantive_version":
        run.response["agent_reference"] = None
    elif fault == "catalogue_only":
        del output[1:]
    elif fault == "citation_in_descriptor":
        item["tools"] = deepcopy(output[1:])
        del output[1:]
    elif fault in {"missing_label", "missing_id", "missing_tools"}:
        item.pop({"missing_label": "server_label", "missing_id": "id", "missing_tools": "tools"
                  }[fault])
    elif fault == "continuation":
        run.response["previous_response_id"] = "other_response"
    else:
        fields = {
            "wrong_label": {"server_label": CATALOGUE_LABEL.upper()},
            "invalid_tool": {"tools": ["string"]},
            "wrong_version": {"agent_reference": dict(item["agent_reference"], version="wrong")},
            "wrong_response": {"response_id": "other_response"},
            "null_response": {"response_id": None}, "error": {"error": "failed"},
            "status": {"status": None}, "arguments": {"arguments": "{}"},
            "unknown": {"future": True},
        }
        if fault.startswith("mcp_"):
            item.update(type=fault, status="completed")
        else:
            item.update(fields.get(fault, {}))
    result = run.send()
    assert result.provider_status == "UNKNOWN"
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id)
    with pytest.raises(ProviderCallError):
        run.send()
    assert len(run.requests) == 1 and run.read_bearer.call_count == 0


class CountedStream(httpx.SyncByteStream):
    def __init__(self, chunks):
        self.chunks = chunks
        self.entered = 0
        self.yielded = 0

    def __iter__(self):
        self.entered += 1
        for chunk in self.chunks:
            self.yielded += 1
            yield chunk


def content_transport(run, stream, headers, *, status=200, on_headers=lambda: None):
    def handle(request):
        if request.url.path.endswith("/content"):
            assert request.method == "GET" and request.headers["accept-encoding"] == "identity"
            assert request.headers["Authorization"] == "Bearer synthetic-read"
            assert str(request.url).startswith(run.operation.project_url + "/openai/v1/containers/")
            run.requests.append(request)
            on_headers()
            return httpx.Response(status, headers=headers, stream=stream)
        return run.handle(request)
    return httpx.MockTransport(handle)


@pytest.mark.parametrize("metadata_size,headers", [
    (None, [("Content-Length", "7900")]),
    (7900, [("Content-Length", "7900"), ("Content-Encoding", "identity")]),
    (7900, []),
    (7900, [("Transfer-Encoding", "chunked")]),
])
def test_same_receipt_one_content_get_delivers_exact_original(tmp_path, metadata_size, headers):
    original = b"synthetic" * 877 + b"1234567"
    assert len(original) == 7900
    run = Scenario(tmp_path, pin=CATALOGUE_PIN)
    run.response.pop("store")
    run.response["output"].insert(0, catalogue_item(run))
    run.file["bytes"] = metadata_size
    result = run.send()
    stream = CountedStream([original[:3000], original[3000:]])
    report = run.read(result.receipt.id, transport=content_transport(run, stream, headers))
    assert stream.entered == 1 and stream.yielded == 2
    assert report.digest == hashlib.sha256(original).hexdigest() and report.content == original
    assert report.response_digest == result.receipt.digest and report.reference == FILE
    store = LocalArtifactStore(tmp_path / "outputs", "test")
    key, saved_digest, size = store.write(run.scope.company_id, run.scope.case_id, uuid4(),
                                          report.content)
    assert saved_digest == report.digest and size == len(report.content)
    assert read_verified_artifact(store, key, report.digest, size) == original
    with (store.root / key).open("r+b") as corrupted:
        corrupted.write(b"!")  # A same-length fault in the disposable object store.
    with pytest.raises(ArtifactError):
        read_verified_artifact(store, key, report.digest, size)
    assert [request.method for request in run.requests] == ["POST", "GET", "GET", "GET"]
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        run.send()


@pytest.mark.parametrize("metadata_size,status,headers", [
    (None, 200, []), (None, 200, [("Content-Length", "0")]),
    (None, 200, [("Content-Length", "-1")]), (None, 200, [("Content-Length", "+2")]),
    (None, 200, [("Content-Length", "2.0")]), (None, 200, [("Content-Length", " 2")]),
    (None, 200, [("Content-Length", "25000001")]), (None, 200, [("Content-Length", "2, 2")]),
    (None, 200, [("Content-Length", "2"), ("Content-Length", "2")]),
    (None, 200, [("Content-Length", "2"), ("Content-Length", "3")]),
    (2, 200, [("Content-Length", "3")]), (2, 200, [("Content-Length", "0")]),
    (None, 206, [("Content-Length", "2")]),
    (None, 302, [("Content-Length", "2"), ("Location", "https://elsewhere.invalid/")]),
    (None, 200, [("Content-Length", "2"), ("Content-Range", "bytes 0-1/2")]),
    (None, 200, [("Content-Length", "2"), ("Transfer-Encoding", "chunked")]),
    (None, 200, [("Transfer-Encoding", "chunked")]),
    (2, 200, [("Content-Length", "2"), ("Transfer-Encoding", "chunked")]),
    (2, 200, [("Transfer-Encoding", "chunked, chunked")]),
    (2, 200, [("Transfer-Encoding", "chunked"), ("Transfer-Encoding", "chunked")]),
    (2, 200, [("Transfer-Encoding", "identity")]),
    (None, 200, [("Content-Length", "2"), ("Content-Encoding", "gzip")]),
    (None, 200, [("Content-Length", "2"), ("Content-Encoding", "")]),
    (None, 200, [("Content-Length", "2"), ("Content-Encoding", "identity, identity")]),
])
def test_invalid_authenticated_headers_reject_before_first_chunk(
    tmp_path, metadata_size, status, headers,
):
    run = Scenario(tmp_path, pin=CATALOGUE_PIN)
    run.file["bytes"] = metadata_size
    result = run.send()
    stream = CountedStream([b"12"])
    transport = content_transport(run, stream, headers, status=status)
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id, transport=transport)
    assert stream.entered == stream.yielded == 0
    assert [request.method for request in run.requests] == ["POST", "GET", "GET", "GET"]
    assert run.archive.read(result.receipt.id) == run.original()


@pytest.mark.parametrize("fault", ["missing", "bool", "string", "negative", "shared_null",
                                   "user_file", "wrong_file", "writer", "late_writer"])
def test_null_fallback_cannot_authorise_file_or_bypass_metadata(tmp_path, fault):
    run = Scenario(tmp_path, pin=None if fault == "shared_null" else CATALOGUE_PIN)
    run.file["bytes"] = None
    result = run.send()
    if fault == "missing":
        del run.file["bytes"]
    elif fault in {"bool", "string", "negative"}:
        run.file["bytes"] = {"bool": True, "string": "2", "negative": -1}[fault]
    elif fault == "user_file":
        run.file["source"] = "user"
    elif fault == "wrong_file":
        run.file["id"] = "foreign"
    elif fault == "writer":
        run.authority.exclusive = False
    def on_headers():
        if fault == "late_writer":
            run.authority.exclusive = False

    stream = CountedStream([b"12"])
    transport = content_transport(run, stream, {"Content-Length": "2"}, on_headers=on_headers)
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id, transport=transport)
    assert stream.entered == 0
    assert sum(request.url.path.endswith("/content") for request in run.requests) == int(
        fault == "late_writer"
    )
    assert run.archive.read(result.receipt.id) == run.original()


@pytest.mark.parametrize("fault", ["short", "extra", "writer", "actor", "timeout", "commit"])
def test_null_size_stream_rechecks_authority_and_exact_length(tmp_path, fault):
    run = Scenario(tmp_path, pin=CATALOGUE_PIN)
    run.file["bytes"] = None
    result = run.send()
    def chunks():
        yield b"1"
        if fault == "writer":
            run.authority.exclusive = False
        if fault == "actor":
            run.authority.active = False
        if fault == "timeout":
            raise httpx.ReadTimeout("Synthetic interrupted file read")
        if fault != "short":
            yield b"23" if fault == "extra" else b"2"
        if fault == "commit":
            run.authority.active = False
    stream = CountedStream(chunks())
    with pytest.raises(ProviderCallError):
        run.read(result.receipt.id, transport=content_transport(
            run, stream, {"Content-Length": "2"},
        ))
    assert stream.entered == 1
    assert [request.method for request in run.requests] == ["POST", "GET", "GET", "GET"]
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        run.send()


class ParserInput(io.BytesIO):
    """Inert response bytes. HTTPResponse reads headers by line, then reads file bytes."""

    def __init__(self, message, before_read=lambda: None):
        super().__init__(message)
        self.reads = 0
        self.before_read = before_read

    def read1(self, size=-1):
        self.reads += 1
        self.before_read()
        return super().read1(min(size, 4))


def use_parser_input(monkeypatch, url_host, message):
    source = ParserInput(message)
    channel = Mock()
    channel.makefile.return_value = source
    opens = []

    def connect(connection):
        assert connection.host == url_host and connection.port == 443
        assert connection._context.check_hostname
        assert connection._context.verify_mode == ssl.CERT_REQUIRED
        opens.append(connection.host)
        connection.sock = channel

    monkeypatch.setattr(native_transport.HTTPSConnection, "connect", connect)
    return source, channel, opens


@pytest.mark.parametrize("status,size,headers,body,expected,prebody", [
    (200, None, ["Content-Length: 2"], b"ok", b"ok", False),
    (200, 2, [], b"ok", b"ok", False),
    (200, 2, ["Transfer-Encoding: chunked"], b"2\r\nok\r\n0\r\n\r\n", b"ok", False),
    (200, 2, ["Transfer-Encoding: chunked"], b"2\r\nok\r\n0\r\nX-Test: checked\r\n\r\n",
     b"ok", False),
    (200, 2, ["Transfer-Encoding: chunked"], b"2\r\nok\r\n0\r\n",
     "V10_INCOMPLETE_BODY", False),
    (200, 2, ["Transfer-Encoding: chunked"], b"2\r\nok\r\n0\r\nX-Test: checked\r\n",
     "V10_INCOMPLETE_BODY", False),
    (200, 2, ["Transfer-Encoding: chunked"], b"2\r\nok\r\n0\r\nContent-Length: 2\r\n\r\n",
     "V10_FILE_FRAMING_INVALID", False),
    (200, None, ["Content-Length: 2", "content-length: 2"], b"ok",
     "V10_FILE_FRAMING_INVALID", True),
    (200, 2, ["Content-Length: 2", "content-length: 2"], b"ok",
     "V10_FILE_FRAMING_INVALID", True),
    (200, None, ["Content-Length: 2, 2"], b"ok",
     "V10_FILE_SIZE_INVALID", True),
    (200, None, ["Content-Length: 2", "Content-Length: 3"], b"ok",
     "V10_FILE_FRAMING_INVALID", True),
    (200, None, ["Content-Length: 2", "Transfer-Encoding: chunked"], b"ok",
     "V10_FILE_FRAMING_INVALID", True),
    (200, 3, ["Content-Length: 2"], b"ok",
     "V10_FILE_SIZE_INVALID", True),
    (206, None, ["Content-Length: 2", "Content-Range: bytes 0-1/3"], b"ok",
     "V10_FILE_READ_DENIED", True),
    (302, None, ["Location: https://elsewhere.invalid/", "Content-Length: 2"], b"ok",
     "V10_FILE_READ_DENIED", True),
    (200, None, ["Content-Length: 2"], b"o",
     "V10_INCOMPLETE_BODY", False),
    (200, None, ["Content-Length: 2"], b"ok!",
     "V10_FILE_SIZE_INVALID", False),
    (200, 2, [], b"ok!",
     "V10_FILE_SIZE_INVALID", False),
    (200, 2, ["Transfer-Encoding: chunked"], b"2\r\nok\r\n1\r\n!\r\n0\r\n\r\n",
     "V10_FILE_SIZE_INVALID", False),
])
def test_default_content_get_preserves_wire_fields_and_checks_body_boundary(
    tmp_path, monkeypatch, status, size, headers, body, expected, prebody,
):
    run = Scenario(tmp_path, pin=CATALOGUE_PIN)
    run.file["bytes"] = size
    receipt = run.send().receipt
    # Model the trusted host admission for this route with all network I/O replaced by fixtures.
    monkeypatch.setattr(socket, "create_connection",
                        Mock(side_effect=AssertionError("Unexpected external connection")))
    run.read_access = replace(run.read_access, qualification="LIVE_METADATA_VERIFIED")
    ordinary_wire = native_transport._wire

    def metadata(client, method, url, *args, **kwargs):
        assert method == "GET" and not url.endswith("/content")
        with httpx.Client(transport=run.service) as synthetic:
            return ordinary_wire(synthetic, method, url, *args, **kwargs)

    monkeypatch.setattr(native_transport, "_wire", metadata)
    lines = [f"HTTP/1.1 {status} Test", *headers, "Connection: close", "", ""]
    encoded = "\r\n".join(lines).encode("ascii") + body
    host = "isolated.services.ai.azure.com"
    source, channel, opens = use_parser_input(monkeypatch, host, encoded)
    if isinstance(expected, str):
        with pytest.raises(ProviderCallError) as denied:
            run.read(receipt.id, transport=None)
        assert str(denied.value) == expected
    else:
        returned = run.read(receipt.id, transport=None)
        assert returned.content == expected
        assert returned.digest == hashlib.sha256(expected).hexdigest()
    assert (source.reads == 0) is prebody
    assert source.closed and channel.close.call_count == 1
    assert opens == [host] and channel.sendall.call_count == 1
    sent = channel.sendall.call_args.args[0]
    assert sent.startswith(b"GET /api/projects/copy/openai/v1/containers/cntr_demo/files/"
                           b"cfile_demo/content HTTP/1.1\r\n")
    assert b"Authorization: Bearer synthetic-read\r\n" in sent
    assert b"Accept-Encoding: identity\r\n" in sent and b"Connection: close\r\n" in sent
    assert [request.method for request in run.requests] == ["POST", "GET", "GET"]
    assert run.archive.read(receipt.id) == run.original()


def test_content_stream_uses_actual_channel_until_deadline_and_closes(monkeypatch):
    source, channel, opens = use_parser_input(
        monkeypatch, "synthetic.example", b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nok",
    )
    interrupted = Event()
    channel.shutdown.side_effect = lambda _: interrupted.set()

    def stalled():
        assert interrupted.wait(2)
        raise TimeoutError("Synthetic read timed out")

    source.before_read = stalled
    with pytest.raises(TimeoutError):
        native_transport._https_content(
            "https://synthetic.example/content", FoundryBearer("synthetic", time.time() + 60),
            lambda: 1, time.monotonic() + 0.1, None,
        )
    assert source.reads == 1 and source.closed and opens == ["synthetic.example"]
    channel.shutdown.assert_called_once_with(socket.SHUT_RDWR)
    assert channel.settimeout.call_count >= 3 and channel.close.call_count == 1


@pytest.mark.parametrize("framing", ["Content-Length: 8", "Transfer-Encoding: chunked"])
def test_default_stream_stops_when_read_authority_changes(monkeypatch, framing):
    chunked = framing.startswith("Transfer-Encoding")
    body = b"8\r\nabcdefgh\r\n0\r\n\r\n" if chunked else b"abcdefgh"
    head = f"HTTP/1.1 200 OK\r\n{framing}\r\nConnection: close\r\n\r\n".encode()
    source, channel, opens = use_parser_input(monkeypatch, "synthetic.example", head + body)
    def check_authority():
        if source.reads:
            raise ProviderCallError("V10_FILE_ORIGIN_UNRESOLVED")
        return 1

    with pytest.raises(ProviderCallError, match="V10_FILE_ORIGIN_UNRESOLVED"):
        native_transport._https_content(
            "https://synthetic.example/content", FoundryBearer("synthetic", time.time() + 60),
            check_authority, time.monotonic() + 2, 8 if chunked else None,
        )
    assert source.reads == 1 and source.closed and opens == ["synthetic.example"]
    assert channel.sendall.call_count == channel.close.call_count == 1


@pytest.mark.parametrize("trust,hostname,success", [
    (True, "synthetic.example", True), (False, "synthetic.example", False),
    (True, "another.example", False),
])
def test_default_https_checks_real_chain_and_hostname(tmp_path, monkeypatch, trust, hostname,
                                                     success):
    # Generate disposable TLS material only for this test's loopback HTTPS peer.
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "synthetic.example")])
    now = datetime.now(UTC)
    certificate = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
                   .public_key(key.public_key()).serial_number(x509.random_serial_number())
                   .not_valid_before(now - timedelta(minutes=1))
                   .not_valid_after(now + timedelta(hours=1))
                   .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
                   .add_extension(x509.SubjectAlternativeName([x509.DNSName("synthetic.example")]),
                                  critical=False)
                   .add_extension(x509.KeyUsage(True, False, False, False, False, True, True,
                                                False, False), critical=True)
                   .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()),
                                  critical=False)
                   .sign(key, hashes.SHA256()))
    cert, key_path = tmp_path / "loopback.pem", tmp_path / "loopback.key"
    cert.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM,
                                           serialization.PrivateFormat.PKCS8,
                                           serialization.NoEncryption()))
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(cert, key_path)
    if trust:
        monkeypatch.setattr(native_transport.certifi, "where", lambda: str(cert))
    create_connection = socket.create_connection
    handshakes, received = [], []
    with socket.socket() as listener:
        listener.settimeout(4)
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)

        def connect(address, timeout, source_address):
            assert address == (hostname, 443)
            handshakes.append(address)
            return create_connection(listener.getsockname(), timeout, source_address)

        monkeypatch.setattr(socket, "create_connection", connect)
        def serve():
            peer, _ = listener.accept()
            with peer:
                try:
                    with server.wrap_socket(peer, server_side=True) as tls:
                        data = b""
                        while b"\r\n\r\n" not in data:
                            part = tls.recv(4096)
                            if not part:
                                return
                            data += part
                        received.append(data)
                        tls.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n"
                                    b"Connection: close\r\n\r\nok")
                except ssl.SSLError:
                    assert not success

        worker = Thread(target=serve)
        worker.start()
        try:
            token = FoundryBearer("synthetic", time.time() + 60)
            arguments = (f"https://{hostname}/content", token, lambda: 3,
                         time.monotonic() + 3, None)
            if success:
                assert native_transport._https_content(*arguments) == b"ok"
            else:
                with pytest.raises(ssl.SSLCertVerificationError):
                    native_transport._https_content(*arguments)
        finally:
            worker.join(4)
    assert not worker.is_alive() and handshakes == [(hostname, 443)]
    assert len(received) == int(success)


def test_protected_save_requires_exact_archived_receipt_and_file_until_dispatch_deadline(
    tmp_path, monkeypatch,
):
    run = Scenario(tmp_path, pin=ISOLATED_COPY)
    receipt = run.send().receipt
    original = run.read(receipt.id)
    assert run.receiver.receipt_deadline(original) is not None
    for changed in (
        replace(original, receipt_id=uuid4()), replace(original, response_digest="0" * 64),
        replace(original, response_id="resp_other"),
        replace(original, reference=replace(original.reference, file_id="cfile_other")),
    ):
        assert run.receiver.receipt_deadline(changed) is None
    monkeypatch.setattr(native_transport, "time", Mock(monotonic=lambda: float("inf")))
    assert run.receiver.receipt_deadline(original) is None


@pytest.mark.parametrize("stage", ["lock", "reply"])
def test_protected_save_peer_uses_shorter_operation_deadline(tmp_path, stage):
    from test_foundry_memory_handoff import NONCE, Pipe
    from test_foundry_v10_demo_receiver import bind, copy_acknowledgement

    from apbra_api import foundry_v10_demo_receiver as demo
    from apbra_api.foundry_memory_handoff import HandoffPlan

    run = Scenario(tmp_path, pin=ISOLATED_COPY)
    grant, _ = bind(run)
    host = demo.V10DemoHost(lambda: None, lambda *_: grant, lambda *_: None)
    emitted = Pipe(copy_acknowledgement(grant))
    host.send_grant(emitted, NONCE, grant)

    class PeerChannel(Pipe):
        waiting_for_reply = False
        read_deadlines = []

        def write(self, value):
            self.waiting_for_reply = True

        def read(self, size, deadline):
            if self.waiting_for_reply:
                self.read_deadlines.append(deadline)
                return b""
            return super().read(size, deadline)

    channel = PeerChannel(bytes(emitted.output))
    plan = HandoffPlan(grant.case.company_id, grant.tenant_id, grant.client_id, grant.expires)
    peer = demo.V10PrivatePeer(channel, host.verification_key, plan)
    peer.receive_grant(NONCE)
    budget = 0.1
    started = time.monotonic()
    wall_start = time.time()
    context = demo._save_proof_deadline.set(started + budget)
    if stage == "lock":
        peer._lock.acquire()
    try:
        assert not peer.exclusive_writer(run.operation, "resp_demo", FILE)
    finally:
        demo._save_proof_deadline.reset(context)
        if stage == "lock":
            peer._lock.release()
    if stage == "lock":
        assert not channel.waiting_for_reply
        assert budget <= time.monotonic() - started < 2
    else:
        assert len(channel.read_deadlines) == 1
        assert 0 < channel.read_deadlines[0] - wall_start < budget + 0.05
        assert channel.read_deadlines[0] < grant.expires

@pytest.mark.parametrize("change", [
    {"project_url": PROJECT}, {"agent_name": AGENT}, {"agent_version": "3"},
    {"deployment": "router"}, {"deployment_version": "2026-01-01"}, {"deployment_sku": "Standard"},
    {"definition_sha256": "a" * 64}, {"analysis_schema_sha256": "b" * 64},
    {"report_design_schema_sha256": "c" * 64}, {"tool": "mcp"}, {"connected_knowledge": True},
    {"connected_knowledge": 0},
])
def test_mvp_v4_requires_exact_registered_definition(monkeypatch, change):
    pin = synthetic_mvp_v4_pin(monkeypatch)
    with pytest.raises(ValidationError):
        MvpV4Pin.model_validate(pin.model_dump() | change)


def test_mvp_v4_rejects_generic_provider_and_wrong_deployment(tmp_path, monkeypatch):
    pin = synthetic_mvp_v4_pin(monkeypatch)
    run = Scenario(tmp_path, pin=pin)
    with pytest.raises(ProviderConfigurationError):
        FoundryAgentResponsesProvider(run.profile, run.send_access,
                                      company_id=run.scope.company_id, transport=run.service)
    wrong = run.profile.model_copy(update={"model_or_deployment": "model-router"})
    wrong_digest = json_digest(wrong.model_dump(mode="json"))
    run.operation = replace(run.operation, profile_sha256=wrong_digest)
    run.receiver = V10ReportTransport(run.operation, run.authority)
    run.profile = wrong
    with pytest.raises(ProviderCallError, match="V10_ROUTE_UNQUALIFIED"):
        run.send()
    assert not run.requests and not run.send_bearer.called


@pytest.mark.parametrize("fault", [None, "wrong_version", "declared_retrieval", "catalogue",
                                    "invocation", "annotation", "reasoning"])
def test_mvp_v4_report_authority_and_original_fail_closed(tmp_path, monkeypatch, fault):
    pin = synthetic_mvp_v4_pin(monkeypatch)
    run = Scenario(tmp_path, pin=pin)
    run.response["tools"] = [{"type": "code_interpreter", "container": {"type": "auto"}}]
    if fault == "wrong_version":
        run.response["agent_reference"]["version"] = "3"
    elif fault == "declared_retrieval":
        run.response["tools"].append({"type": "mcp"})
    elif fault in {"catalogue", "invocation", "reasoning"}:
        kinds = {"catalogue": "mcp_list_tools", "invocation": "mcp_call", "reasoning": "reasoning"}
        run.response["output"].insert(0, {"id": "extra", "type": kinds[fault]})
    elif fault == "annotation":
        run.response["output"][-1]["content"][0]["annotations"].append(
            {"type": "file_citation", "file_id": "retrieval"}
        )
    result = run.send()
    assert run.archive.read(result.receipt.id) == run.original()
    if fault:
        assert result.provider_status == "UNKNOWN"
        with pytest.raises(ProviderCallError):
            run.read(result.receipt.id)
        assert len(run.requests) == 1 and not run.read_bearer.called
    else:
        original = run.read(result.receipt.id)
        assert original.content == REPORT_BYTES
        assert original.digest == hashlib.sha256(REPORT_BYTES).hexdigest()


def _prepend_reasoning(response):
    """Synthetic copy of the status-less metadata shape. Keep the opaque value inert."""
    for item in response["output"]:
        item.update(response_id=response["id"], agent_reference=response["agent_reference"].copy())
    response["output"].insert(0, {
        "type": "reasoning", "id": "rs_fixture", "response_id": response["id"],
        "agent_reference": response["agent_reference"].copy(),
        "content": [], "summary": [], "encrypted_content": "opaque synthetic metadata",
    })


def _saved_analysis(run, receipt, **profile_changes):
    from apbra_api.native_contracts import SavedNativeContract

    return SavedNativeContract(
        run.archive.read(receipt.id), receipt_id=receipt.id, task="REQUIREMENT_ANALYSIS",
        profile=run.profile.model_copy(update=profile_changes),
        metadata={
            "knowledge_binding": run.operation.knowledge_binding,
            "knowledge_scope": run.operation.knowledge_scope,
            "agent_version": run.operation.agent_version,
            "qualification": run.send_access.qualification,
        },
    )


@pytest.mark.parametrize("stage", ["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"])
@pytest.mark.parametrize("with_metadata", [False, True])
def test_tenant_v4_reasoning_preserves_answer_and_original(
    tmp_path, monkeypatch, stage, with_metadata,
):
    from test_tenant_foundry_direct import UNRELATED, tenant_scenario

    for text, goal in ((CSV, GOAL), (UNRELATED, "Show total quantity by region.")):
        run = tenant_scenario(tmp_path, monkeypatch, text, stage)
        run.operation = replace(run.operation, goal=goal)
        run.rebind()
        native_transport.validate_tenant_request(run.operation, run.profile, run.request)
        if with_metadata:
            _prepend_reasoning(run.response)
        raw = run.original()
        result = run.send()
        assert result.provider_status == "completed"
        assert run.archive.read(result.receipt.id) == raw
        assert result.receipt.digest == hashlib.sha256(raw).hexdigest()
        body = json.loads(run.requests[0].content)
        context = json.loads(body["input"][0]["content"])["context"]
        assert context["caseFiles"][0]["sourceText"] == text
        if stage == "REQUIREMENT_ANALYSIS":
            answer = _saved_analysis(run, result.receipt).structured(run.request)
            assert answer.value == {"state": "NEEDS_CLARIFICATION"}
            assert answer.grounding["observedToolCount"] == 0
            assert answer.grounding["references"] == []
            assert "opaque synthetic metadata" not in json.dumps(answer.grounding)
            assert answer.source_receipt_id == str(result.receipt.id)
        else:
            original = run.read(result.receipt.id)
            assert original.content == REPORT_BYTES
            assert original.response_digest == result.receipt.digest
            assert original.reference == FILE
        with pytest.raises(ProviderCallError, match="V10_DISPATCH_CONSUMED"):
            run.send()
        assert sum(r.method == "POST" for r in run.requests) == 1


@pytest.mark.parametrize("fault", [
    "wrong-response", "missing-link", "wrong-agent", "wrong-version", "missing-root",
    "missing-agent", "blank-id", "collision", "duplicate", "out-of-order", "status",
    "summary", "content", "empty-opaque", "wrong-type", "arguments", "tool",
    "metadata-only", "unfinished-answer", "previous-response", "wrong-answer-link",
    "wrong-answer-agent", "connected-tool", "other-agent-tool", "parent-id-collision",
])
def test_v4_reasoning_rejected_at_both_boundaries(tmp_path, monkeypatch, fault):
    from test_tenant_foundry_direct import tenant_scenario

    run = tenant_scenario(tmp_path, monkeypatch)
    _prepend_reasoning(run.response)
    output = run.response["output"]
    metadata, answer = output
    if fault == "wrong-response":
        metadata["response_id"] = "resp_other"
    elif fault == "missing-link":
        del metadata["response_id"]
    elif fault == "wrong-agent":
        metadata["agent_reference"]["name"] = "other"
    elif fault == "wrong-version":
        metadata["agent_reference"]["version"] = "3"
    elif fault == "missing-root":
        del run.response["agent_reference"]
    elif fault == "missing-agent":
        del metadata["agent_reference"]
    elif fault == "blank-id":
        metadata["id"] = ""
    elif fault == "collision":
        answer["id"] = metadata["id"]
    elif fault == "duplicate":
        output.insert(1, dict(metadata, id="rs_second"))
    elif fault == "out-of-order":
        output.reverse()
    elif fault == "status":
        metadata["status"] = "completed"
    elif fault in {"summary", "content"}:
        metadata[fault] = [{"type": "output_text", "text": "{}"}]
    elif fault == "empty-opaque":
        metadata["encrypted_content"] = ""
    elif fault == "wrong-type":
        metadata["encrypted_content"] = {"message": "not opaque"}
    elif fault == "arguments":
        metadata["arguments"] = "{}"
    elif fault == "tool":
        output.append({"type": "mcp_call", "status": "completed", "id": "call_other"})
    elif fault == "metadata-only":
        output.remove(answer)
    elif fault == "unfinished-answer":
        del answer["status"]
    elif fault == "previous-response":
        run.response["previous_response_id"] = "resp_earlier"
    elif fault == "wrong-answer-link":
        answer["response_id"] = "resp_other"
    elif fault == "wrong-answer-agent":
        answer["agent_reference"]["name"] = "other"
    elif fault == "connected-tool":
        run.response["tools"] = [{"type": "mcp"}]
    elif fault == "other-agent-tool":
        run.response["tool_choice"] = {"type": "code_interpreter"}
    elif fault == "parent-id-collision":
        answer["id"] = run.response["id"]
    result = run.send()
    assert result.provider_status == "UNKNOWN"
    assert run.archive.read(result.receipt.id) == run.original()
    with pytest.raises(ProviderCallError):
        _saved_analysis(run, result.receipt)
    assert len(run.requests) == 1


def test_v4_reasoning_preserves_original_answer_error_path(tmp_path, monkeypatch):
    from test_tenant_foundry_direct import tenant_scenario

    from apbra_api.model_provider import ProviderContractError

    run = tenant_scenario(tmp_path, monkeypatch)
    _prepend_reasoning(run.response)
    run.response["output"][1]["content"][0]["text"] = '{"state":1,"state":2}'
    result = run.send()
    assert result.provider_status == "UNKNOWN"
    with pytest.raises(ProviderContractError, match="NATIVE_OUTPUT_JSON_INVALID") as failure:
        _saved_analysis(run, result.receipt)
    assert failure.value.contract_finding["path"] == "/output/1/content/0/text"


def test_v4_reasoning_bound_to_saved_profile(tmp_path, monkeypatch):
    from test_tenant_foundry_direct import tenant_scenario

    run = tenant_scenario(tmp_path, monkeypatch)
    _prepend_reasoning(run.response)
    result = run.send()
    assert result.provider_status == "completed"
    for change in (
        {"agent_version": "3"}, {"endpoint": profile().endpoint},
        {"endpoint": run.profile.endpoint.replace("fixture.services.", "other.services.")},
        {"model_or_deployment": "other"}, {"configuration_id": "mvp-v4:" + "a" * 64},
    ):
        with pytest.raises(ProviderCallError):
            _saved_analysis(run, result.receipt, **change)


@pytest.mark.parametrize("fault", ["interpreter", "citation", "writer", "legacy"])
def test_reasoning_cannot_authorise_report_read(tmp_path, monkeypatch, fault):
    from test_tenant_foundry_direct import tenant_scenario

    run = (Scenario(tmp_path) if fault == "legacy" else
           tenant_scenario(tmp_path, monkeypatch, purpose="FULL_REPORT_ARTIFACT"))
    _prepend_reasoning(run.response)
    output = run.response["output"]
    if fault == "interpreter":
        output[1]["status"] = "incomplete"
    elif fault == "citation":
        output[-1]["content"][0]["annotations"][0]["container_id"] = "cntr_other"
    result = run.send()
    assert result.provider_status == ("completed" if fault == "writer" else "UNKNOWN")
    if fault == "writer":
        run.authority.exclusive = False
    with pytest.raises(ProviderCallError, match="V10_FILE_ORIGIN_UNRESOLVED"):
        run.read(result.receipt.id)
    assert bool(run.authority.writer_checks) is (fault == "writer")
    assert len(run.requests) == 1 and not run.read_bearer.called
