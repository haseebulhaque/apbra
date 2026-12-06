"""Signed admission and independent original-file verification."""

import base64
import binascii
import http.client
import json
import re
from dataclasses import asdict, dataclass
from hashlib import sha256
from hmac import compare_digest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature


HEX = re.compile(r"[0-9a-f]{64}", re.ASCII)
IDENTITY = re.compile(r"[a-zA-Z0-9_.:-]{1,128}", re.ASCII)
ETAG = re.compile(r'"[a-zA-Z0-9-]{1,128}"', re.ASCII)


class Denied(ValueError):
    pass


def require(condition):
    if not condition:
        raise Denied("Invalid or unavailable authoring proof")


def digest(data):
    return sha256(data).hexdigest()


def canonical(record):
    return json.dumps(asdict(record), sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


def signed_bytes(domain, record):
    return b"APBRA-maintenance-proof-v1\0" + domain + b"\0" + canonical(record)


def encode(data):
    return base64.b64encode(data).decode("ascii")


def decode(value):
    require(isinstance(value, str))
    try:
        result = base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error):
        raise Denied("Invalid base64") from None
    require(encode(result) == value)
    return result


def strict_json(data):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result)
            result[key] = value
        return result

    def reject_constant(_):
        raise Denied("Invalid JSON value")

    return json.loads(data, object_pairs_hook=unique_object, parse_constant=reject_constant)


def verify(key, domain, record, signature):
    require(isinstance(key, ec.EllipticCurvePublicKey) and isinstance(key.curve, ec.SECP256R1))
    require(isinstance(signature, bytes) and len(signature) == 64)
    r = int.from_bytes(signature[:32], "big")
    s = int.from_bytes(signature[32:], "big")
    try:
        key.verify(encode_dss_signature(r, s), signed_bytes(domain, record), ec.ECDSA(hashes.SHA256()))
    except InvalidSignature:
        raise Denied("Invalid signature") from None


@dataclass(frozen=True)
class Grant:
    operation: str
    nonce: str
    case_context: str
    source_digest: str
    agent_pin: str
    writer: str
    start: int
    expires: int
    maximum_bytes: int

    @property
    def object_name(self):
        return self.operation + ".zip"

    def validate(self, now):
        for value in (self.operation, self.nonce, self.case_context, self.source_digest, self.agent_pin):
            require(isinstance(value, str) and HEX.fullmatch(value))
        require(isinstance(self.writer, str) and IDENTITY.fullmatch(self.writer))
        require(all(type(value) is int for value in (self.start, self.expires, self.maximum_bytes)))
        require(self.start <= now < self.expires and self.maximum_bytes > 0)


@dataclass(frozen=True)
class Receipt:
    grant: Grant
    storage_request: str
    object_etag: str
    created: int
    byte_count: int
    sha256: str


@dataclass(frozen=True)
class Observation:
    grant: Grant
    response_id: str
    tool_item_id: str
    authenticated_response_digest: str
    receipt_envelope_digest: str
    observed_at: int


@dataclass(frozen=True)
class CurrentAuthority:
    """Read live by the receiver from authoritative case, identity and lease sources."""

    writers: frozenset[str]
    reader: str
    case_active: bool
    operation_active: bool
    agent_pin: str


def envelope_digest(receipt, signature):
    return digest(canonical(receipt) + b"\0" + signature)


def tool_output(receipt, signature):
    return {"receipt": asdict(receipt), "signature": encode(signature),
            "receipt_digest": envelope_digest(receipt, signature)}


class BlobReader:
    """Conditional GET using the receiver's separately admitted read-only identity."""

    def __init__(self, credential, storage_host):
        require(re.fullmatch(r"[a-z0-9]{3,24}\.blob\.core\.windows\.net", storage_host))
        self.credential = credential
        self.storage_host = storage_host

    def read_original(self, object_name, etag, length):
        require(re.fullmatch(r"[0-9a-f]{64}\.zip", object_name) and ETAG.fullmatch(etag))
        require(type(length) is int and length > 0)
        credential = self.credential.get_token("https://storage.azure.com/.default")
        connection = http.client.HTTPSConnection(self.storage_host, timeout=15)
        try:
            connection.request("GET", "/maintenance/" + object_name, headers={
                "Authorization": "Bearer " + credential.token, "If-Match": etag,
                "x-ms-version": "2023-11-03", "Accept-Encoding": "identity",
            })
            response = connection.getresponse()
            headers = response.headers
            require(response.status == 200 and headers.get_all("ETag", []) == [etag])
            require(headers.get_all("Content-Length", []) == [str(length)])
            require(not headers.get_all("Transfer-Encoding"))
            require(headers.get_all("Content-Encoding", []) in ([], ["identity"]))
            original = response.read(length + 1)
            require(len(original) == length)
            return etag, original
        finally:
            connection.close()


class Verifier:
    """Verify independently observed provider output and read back exactly its bytes."""

    def __init__(self, writer_public, observer_public, reader, clock, read_authority, read_object):
        require(writer_public.public_numbers() != observer_public.public_numbers())
        self.writer_public = writer_public
        self.observer_public = observer_public
        self.reader = reader
        self.clock = clock
        self.read_authority = read_authority
        self.read_object = read_object

    def require_authority(self, grant):
        grant.validate(self.clock())
        authority = self.read_authority(grant)
        require(isinstance(authority, CurrentAuthority))
        require(authority.case_active is True and authority.operation_active is True)
        require(authority.agent_pin == grant.agent_pin and authority.reader == self.reader)
        require(authority.writers == frozenset({grant.writer}) and grant.writer != self.reader)
        grant.validate(self.clock())

    def read_original(self, *, grant, receipt, receipt_signature, observation, observation_signature,
                      response_id, tool_item_id):
        now = self.clock()
        grant.validate(now)
        require(receipt.grant == observation.grant == grant)
        require(type(receipt.created) is int and type(observation.observed_at) is int)
        require(grant.start <= receipt.created <= observation.observed_at <= now)
        require(type(receipt.byte_count) is int and 0 < receipt.byte_count <= grant.maximum_bytes)
        require(IDENTITY.fullmatch(receipt.storage_request) and ETAG.fullmatch(receipt.object_etag))
        require(HEX.fullmatch(receipt.sha256) and HEX.fullmatch(observation.authenticated_response_digest))
        require(IDENTITY.fullmatch(response_id) and IDENTITY.fullmatch(tool_item_id))
        require((observation.response_id, observation.tool_item_id) == (response_id, tool_item_id))
        verify(self.writer_public, b"tool", receipt, receipt_signature)
        verify(self.observer_public, b"observer", observation, observation_signature)
        require(compare_digest(observation.receipt_envelope_digest, envelope_digest(receipt, receipt_signature)))
        self.require_authority(grant)
        etag, content = self.read_object(grant.object_name, receipt.object_etag, receipt.byte_count)
        require(etag == receipt.object_etag and isinstance(content, bytes) and len(content) == receipt.byte_count)
        require(compare_digest(digest(content), receipt.sha256))
        self.require_authority(grant)
        return content

    def before_commit(self, staged_content, **proof):
        require(compare_digest(self.read_original(**proof), staged_content))


def observe_authenticated_response(grant, raw_response, receipt, signature, now,
                                   expected_reference, expected_server, expected_tool):
    """Project a native MCP result captured by a separate authenticated observer.

    Field compatibility remains subject to qualification against the actual provider.
    """
    grant.validate(now)
    require(receipt.grant == grant and grant.start <= receipt.created <= now)
    response = strict_json(raw_response)
    require(isinstance(response, dict) and response.get("status") == "completed")
    require(response.get("agent_reference") == expected_reference)
    response_id = response.get("id")
    require(isinstance(response_id, str) and IDENTITY.fullmatch(response_id))
    items = response.get("output")
    require(isinstance(items, list) and items)
    seen = set()
    calls = []
    catalogue_seen = False
    for item in items:
        require(isinstance(item, dict))
        identifier = item.get("id")
        require(isinstance(identifier, str) and IDENTITY.fullmatch(identifier) and identifier not in seen)
        seen.add(identifier)
        require(item.get("agent_reference", expected_reference) == expected_reference)
        require(item.get("response_id", response_id) == response_id and item.get("error") is None)
        kind = item.get("type")
        if kind == "mcp_list_tools":
            require(not catalogue_seen and item.get("server_label") == expected_server)
            require(set(item) <= {"type", "id", "server_label", "tools", "agent_reference", "response_id", "error"})
            tools = item.get("tools")
            require(isinstance(tools, list) and len(tools) == 1 and isinstance(tools[0], dict))
            require(tools[0].get("name") == expected_tool)
            catalogue_seen = True
        elif kind == "message":
            require(item.get("role") == "assistant" and item.get("status") == "completed")
        elif kind == "reasoning":
            require(item.get("status") in (None, "completed"))
        else:
            require(kind == "mcp_call" and item.get("status") == "completed")
            require(item.get("server_label") == expected_server and item.get("name") == expected_tool)
            calls.append(item)
    require(len(calls) == 1)
    call = calls[0]
    output = strict_json(call.get("output", ""))
    require(output == tool_output(receipt, signature))
    return Observation(grant, response_id, call["id"], digest(raw_response), output["receipt_digest"], now)
