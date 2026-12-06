"""Authenticated MCP authoring ingress and Azure create-only writer."""

import http.client
import json
import os
import re
import time
from dataclasses import dataclass
from hashlib import sha256
from threading import Lock

import azure.functions as func
from azure.core.exceptions import ClientAuthenticationError
from azure.identity import ManagedIdentityCredential
from cryptography.hazmat.primitives.serialization import load_pem_public_key

from authoring import compile_report, fields
from receipt import (
    ETAG, HEX, IDENTITY, Denied, Grant, Receipt, decode, digest, require,
    signed_bytes, strict_json, tool_output, verify,
)


TOOL = "compile_editable_report"
MCP_VERSIONS = ("2025-03-26", "2025-06-18", "2025-11-25")
app = func.FunctionApp()
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
CLAIM = "http://schemas.microsoft.com/identity/claims/"
OID = (CLAIM + "objectidentifier", "oid")
TENANT = (CLAIM + "tenantid", "tid")


@dataclass(frozen=True)
class Profile:
    tenant: str
    caller: str
    audience: str
    writer: str
    agent_pin: str
    maximum_bytes: int


def check_caller(encoded_principal, profile):
    require(isinstance(encoded_principal, str) and 0 < len(encoded_principal) <= 64_000)
    principal = strict_json(decode(encoded_principal))
    require(isinstance(principal, dict) and principal.get("auth_typ") == "aad")
    claims = principal.get("claims")
    require(isinstance(claims, list) and all(isinstance(claim, dict) for claim in claims))

    def unique_claim(names):
        values = [claim.get("val") for claim in claims if claim.get("typ") in names]
        require(len(values) == 1)
        return values[0]

    require(unique_claim(OID) == profile.caller and unique_claim(TENANT) == profile.tenant)
    require(unique_claim(("aud",)) == profile.audience)


class AuthoringService:
    def __init__(self, profile, grant_public, claim_operation, put_original, signer, clock):
        self.profile = profile
        self.grant_public = grant_public
        self.claim_operation = claim_operation
        self.put_original = put_original
        self.signer = signer
        self.clock = clock
        self.in_flight = Lock()

    def compile(self, parameters):
        fields(parameters, "grant", "grant_signature", "source_csv", "design")
        grant = Grant(**parameters["grant"])
        verify(self.grant_public, b"grant", grant, decode(parameters["grant_signature"]))
        grant.validate(self.clock())
        require(grant.writer == self.profile.writer and grant.agent_pin == self.profile.agent_pin)
        require(grant.maximum_bytes <= self.profile.maximum_bytes)
        source = decode(parameters["source_csv"])
        require(digest(source) == grant.source_digest)
        require(self.in_flight.acquire(blocking=False))
        try:
            content = compile_report(source, parameters["design"], grant.maximum_bytes)
            grant.validate(self.clock())
            # Consume the storage opportunity before attempting the original.
            # A successful or uncertain subsequent operation must leave this
            # marker intact. A duplicate can never take over the claim.
            self.claim_operation(grant.operation)
            grant.validate(self.clock())
            etag, request_id = self.put_original(grant.object_name, content)
            created = self.clock()
            grant.validate(created)
            require(isinstance(etag, str) and ETAG.fullmatch(etag))
            require(isinstance(request_id, str) and IDENTITY.fullmatch(request_id))
            receipt = Receipt(grant, request_id, etag, created, len(content), digest(content))
            signature = self.signer(signed_bytes(b"tool", receipt))
            grant.validate(self.clock())
            require(isinstance(signature, bytes) and len(signature) == 64)
            return tool_output(receipt, signature)
        finally:
            self.in_flight.release()


class AzureWriter:
    """Single HTTPS attempts with no redirects, overwrite, list or delete."""

    def __init__(self, credential, storage_host, vault_host, versioned_key_path):
        require(re.fullmatch(r"[a-z0-9]{3,24}\.blob\.core\.windows\.net", storage_host))
        require(re.fullmatch(r"[a-z0-9-]{3,24}\.vault\.azure\.net", vault_host))
        require(re.fullmatch(r"/keys/[a-zA-Z0-9-]{1,127}/[a-f0-9]{32}", versioned_key_path))
        self.credential = credential
        self.storage_host = storage_host
        self.vault_host = vault_host
        self.versioned_key_path = versioned_key_path

    def request(self, host, method, path, scope, headers, body, expected_status, max_response):
        token = self.credential.get_token(scope)
        connection = http.client.HTTPSConnection(host, timeout=15)
        try:
            connection.request(method, path, body, {**headers, "Authorization": "Bearer " + token.token})
            response = connection.getresponse()
            require(response.status == expected_status)
            data = response.read(max_response + 1)
            require(len(data) <= max_response)
            return response.headers, data
        finally:
            connection.close()

    def create_blob(self, path, content, content_type):
        headers, _ = self.request(
            self.storage_host, "PUT", path, "https://storage.azure.com/.default",
            {"If-None-Match": "*", "x-ms-blob-type": "BlockBlob", "x-ms-version": "2023-11-03",
             "Content-Type": content_type}, content, 201, 0,
        )
        require(len(headers.get_all("ETag", [])) == len(headers.get_all("x-ms-request-id", [])) == 1)
        return headers["ETag"], headers["x-ms-request-id"]

    def claim_operation(self, operation):
        require(HEX.fullmatch(operation))
        self.create_blob("/maintenance/claims/" + operation, b"", "application/octet-stream")

    def put_original(self, name, content):
        require(re.fullmatch(r"[0-9a-f]{64}\.zip", name))
        return self.create_blob("/maintenance/" + name, content, "application/zip")

    def sign(self, message):
        message_hash = sha256(message).digest()
        # Key Vault's REST Sign API takes a base64url-encoded digest.
        from base64 import urlsafe_b64decode, urlsafe_b64encode

        value = urlsafe_b64encode(message_hash).rstrip(b"=").decode("ascii")
        _, data = self.request(
            self.vault_host, "POST", self.versioned_key_path + "/sign?api-version=7.4",
            "https://vault.azure.net/.default", {"Content-Type": "application/json"},
            json.dumps({"alg": "ES256", "value": value}).encode(), 200, 4096,
        )
        result = strict_json(data)
        require(result.get("kid") == "https://" + self.vault_host + self.versioned_key_path)
        signature = result.get("value")
        require(isinstance(signature, str) and re.fullmatch(r"[A-Za-z0-9_-]{86}", signature))
        return urlsafe_b64decode(signature + "==")


def build_service():
    """No default credentials, mock identities or provider calls during import."""
    tenant = os.environ["APBRA_AUTHOR_TENANT"]
    caller = os.environ["APBRA_AUTHOR_PROJECT_PRINCIPAL"]
    audience = os.environ["APBRA_AUTHOR_AUDIENCE"]
    writer = os.environ["APBRA_AUTHOR_WRITER"]
    pin = os.environ["APBRA_AUTHOR_AGENT_PIN"]
    require(all(re.fullmatch(UUID, value) for value in (tenant, caller, writer)))
    require(re.fullmatch(r"(?:api://)?" + UUID, audience) and HEX.fullmatch(pin))
    require(caller != writer)
    profile = Profile(tenant, caller, audience, writer, pin, int(os.environ["APBRA_AUTHOR_MAXIMUM_BYTES"]))
    require(profile.maximum_bytes > 0)
    grant_public = load_pem_public_key(decode(os.environ["APBRA_AUTHOR_GRANT_PUBLIC_PEM"]))
    azure = AzureWriter(ManagedIdentityCredential(), os.environ["APBRA_AUTHOR_STORAGE_HOST"],
                        os.environ["APBRA_AUTHOR_VAULT_HOST"], os.environ["APBRA_AUTHOR_VERSIONED_KEY_PATH"])
    return AuthoringService(profile, grant_public, azure.claim_operation, azure.put_original, azure.sign,
                            lambda: int(time.time()))


def tool_description():
    return {
        "name": TOOL, "description": "Compile a typed editable report from the signed, admitted CSV.",
        "inputSchema": {"type": "object", "additionalProperties": False,
                        "required": ["grant", "grant_signature", "source_csv", "design"],
                        "properties": {
                            "grant": {"type": "object"},
                            "grant_signature": {"type": "string"},
                            "source_csv": {"type": "string"},
                            "design": {"type": "object", "additionalProperties": False,
                                       "required": ["title", "table", "columns", "measure", "visuals"],
                                       "properties": {
                                           "title": {"type": "string"}, "table": {"type": "string"},
                                           "columns": {"type": "array", "items": {
                                               "type": "object", "required": ["name", "type"],
                                               "properties": {"name": {"type": "string"},
                                                              "type": {"enum": ["text", "integer"]}}}},
                                           "measure": {"type": "object", "required": ["name", "sum"],
                                                       "properties": {"name": {"type": "string"},
                                                                      "sum": {"type": "string"}}},
                                           "visuals": {"type": "array", "items": {
                                               "type": "object", "required": ["kind", "categories"],
                                               "properties": {"kind": {"enum": ["card", "stacked_column", "matrix"]},
                                                              "categories": {"type": "array",
                                                                             "items": {"type": "string"}}}}},
                                       }},
                        }},
    }


def dispatch(service, request):
    require(isinstance(request, dict) and request.get("jsonrpc") == "2.0")
    method = request.get("method")
    params = request.get("params", {})
    require(isinstance(params, dict))
    if method == "notifications/initialized":
        require("id" not in request and not params)
        return None
    identifier = request.get("id")
    require(type(identifier) in (int, str))
    if method == "initialize":
        version = params.get("protocolVersion")
        result = {"protocolVersion": version if version in MCP_VERSIONS else MCP_VERSIONS[-1],
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "apbra-authoring", "version": "1.0.0"}}
    elif method == "tools/list":
        require(not params)
        result = {"tools": [tool_description()]}
    else:
        require(method == "tools/call")
        fields(params, "name", "arguments")
        require(params["name"] == TOOL)
        output = service.compile(params["arguments"])
        result = {"content": [{"type": "text", "text": json.dumps(output, separators=(",", ":"))}]}
    return {"jsonrpc": "2.0", "id": identifier, "result": result}


_service = None
_service_lock = Lock()


@app.route(
    route="mcp", trigger_arg_name="request", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS
)
def mcp(request):
    global _service
    try:
        # App Service Entra authentication must be enabled and verified on this
        # deployment. ANONYMOUS here disables the parallel Functions key system.
        with _service_lock:
            if _service is None:
                _service = build_service()
        check_caller(request.headers.get("X-MS-CLIENT-PRINCIPAL"), _service.profile)
        body = request.get_body()
        require(len(body) <= 400_000)
        response = dispatch(_service, strict_json(body))
        if response is None:
            return func.HttpResponse(status_code=202)
        return func.HttpResponse(json.dumps(response), mimetype="application/json")
    except (Denied, ValueError, TypeError, UnicodeError, RecursionError):
        return func.HttpResponse("Authoring request rejected", status_code=400)
    except (OSError, KeyError, http.client.HTTPException, ClientAuthenticationError):
        return func.HttpResponse("Authoring unavailable", status_code=503)
