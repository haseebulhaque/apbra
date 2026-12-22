"""Private, case-bound bridge to the released saved-v10 transport.

The ordinary product supplies current database authority. Only the owned host
can attest the selected runtime, finite allowance and independent file origin.
"""

from __future__ import annotations

import hashlib
import json
import re
import secrets
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from fractions import Fraction
from threading import Event, Lock, Thread
from typing import Annotated, Any, Literal
from uuid import UUID, uuid4

import httpx
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    model_serializer,
    model_validator,
)

from .evidence import MAX_EVIDENCE_BYTES
from .foundry_artifacts import GeneratedFile
from .foundry_memory_handoff import MAX_FRAME, Channel, HandoffPlan, exact, pairs, require
from .foundry_v10_report_transport import (
    DEMO_SOURCE_SHA256,
    MvpV4Pin,
    NativeFoundryPin,
    V10Operation,
    V10Original,
    V10ReportTransport,
)
from .model_provider import (
    NO_CONNECTED_KNOWLEDGE,
    FoundryAccess,
    FoundryKnowledgeScope,
    ProviderCallError,
    ProviderProfile,
    ProviderRequest,
)
from .native_contracts import digest
from .native_response_archive import NativeResponseArchive
from .native_response_probe import NativeReceiveResult

# Only the current protected-save worker caps waits on the shared private peer.
_save_proof_deadline: ContextVar[float | None] = ContextVar("v10_save_proof_deadline", default=None)

Purpose = Literal["REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT"]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Amount = Annotated[str, Field(pattern=r"^(0|[1-9][0-9]*)(\.[0-9]+)?$")]
MVP_V4_MAX_CEILING_AUD = 25


class _Private(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class V10DemoCase(_Private):
    company_id: UUID
    actor_id: UUID
    membership_id: UUID
    session_id: UUID
    case_id: UUID
    settings_id: UUID
    settings_digest: Digest
    source_id: UUID
    request_version_id: UUID
    source_digest: Digest
    source_byte_count: int | None = Field(default=None, strict=True, gt=0, le=MAX_EVIDENCE_BYTES)
    goal: str = Field(min_length=1, repr=False)
    project_url: str = Field(repr=False)
    agent_name: str
    knowledge_binding: str
    knowledge_scope: FoundryKnowledgeScope
    profile_sha256: Digest
    copy_pin: NativeFoundryPin | None = None

    @model_validator(mode="after")
    def pinned_route(self) -> V10DemoCase:
        if self.copy_pin is not None and (self.project_url, self.agent_name) != (
            self.copy_pin.project_url, self.copy_pin.agent_name,
        ):
            raise ValueError("The admitted case does not match the pinned Foundry source")
        if isinstance(self.copy_pin, MvpV4Pin):
            if (self.knowledge_scope, self.knowledge_binding) != ("NONE", NO_CONNECTED_KNOWLEDGE):
                raise ValueError("MVP v4 requires no connected Knowledge")
        elif self.source_byte_count is not None:
            raise ValueError("Only the tenant MVP v4 route accepts a new source binding")
        elif self.knowledge_scope == "NONE":
            raise ValueError("No connected Knowledge requires MVP v4")
        return self

    @model_serializer(mode="wrap")
    def serialize_case(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        result: dict[str, Any] = handler(self)
        if self.copy_pin is None:
            # Preserve the historical grant encoding for the original offline fixtures.
            result.pop("copy_pin", None)
        if self.source_byte_count is None:
            result.pop("source_byte_count", None)
        return result

    def source_authorized(self) -> bool:
        if self.source_byte_count is None:
            return self.source_digest == DEMO_SOURCE_SHA256
        return (isinstance(self.copy_pin, MvpV4Pin) and type(self.source_byte_count) is int
                and 0 < self.source_byte_count <= MAX_EVIDENCE_BYTES)

    def matches_source(self, operation: V10Operation) -> bool:
        return (
            operation.source_id == self.source_id
            and operation.request_version_id == self.request_version_id
            and operation.source_digest == self.source_digest
            and operation.source_byte_count == self.source_byte_count
        )

    @property
    def agent_version(self) -> str:
        return self.copy_pin.agent_version if self.copy_pin is not None else "10"


class V10DemoGrant(_Private):
    case: V10DemoCase
    tenant_id: UUID
    client_id: UUID
    home_account_id: str = Field(pattern=r"^[A-Za-z0-9_.-]{1,255}$", repr=False)
    period: str
    expires: float = Field(strict=True, allow_inf_nan=False)
    posted_aud: Amount
    unposted_aud: Amount
    outstanding_aud: Amount
    ceiling_aud: Amount
    analysis_reserve_aud: Amount
    report_reserve_aud: Amount
    # Actual host evidence covers identity/permissions, the qualified saved definition,
    # knowledge and unseeded auto interpreter, and all-in metering for each action.
    runtime_evidence_sha256: Digest
    rights_evidence_sha256: Digest
    analysis_bound_sha256: Digest
    report_bound_sha256: Digest

    def current(self) -> bool:
        now = time.time()
        if self.expires <= now:
            return False
        try:
            current = datetime.fromtimestamp(now, UTC)
            next_month = datetime(
                current.year + (current.month == 12), current.month % 12 + 1, 1, tzinfo=UTC
            )
            ceiling = Fraction(self.ceiling_aud)
            if isinstance(self.case.copy_pin, MvpV4Pin) and ceiling > MVP_V4_MAX_CEILING_AUD:
                return False
            analysis = Fraction(self.analysis_reserve_aud)
            report = Fraction(self.report_reserve_aud)
            total = sum(map(Fraction, (self.posted_aud, self.unposted_aud, self.outstanding_aud)))
            return (
                self.period == current.strftime("%Y-%m")
                and self.expires <= next_month.timestamp()
                and analysis > 0
                and report > 0
                and total + analysis + report <= ceiling
            )
        except (ArithmeticError, ValueError, OverflowError):
            return False


def _denied() -> ProviderCallError:
    return ProviderCallError("V10_AUTHORITY_UNAVAILABLE")


def _ok(callback: Callable[[], bool]) -> bool:
    try:
        return callback() is True
    except Exception:
        return False


class V10DemoReceiver:
    """Typed composition capability. No credentials, JSON or URL grants it via HTTP."""

    def __init__(
        self,
        grant: V10DemoGrant,
        dispatch_access: FoundryAccess,
        read_access: FoundryAccess,
        *,
        host_current: Callable[[], bool],
        authorize_stage: Callable[[V10Operation], bool],
        exclusive_writer: Callable[[V10Operation, str, GeneratedFile], bool],
        transport: httpx.MockTransport | None = None,
    ) -> None:
        self._grant = V10DemoGrant.model_validate_json(grant.model_dump_json())
        self.case = self._grant.case
        if (
            not self._grant.current()
            or transport is None and self.case.copy_pin is None
            or (transport is None or isinstance(self.case.copy_pin, MvpV4Pin))
            and not self.case.source_authorized()
            or dispatch_access.credential == read_access.credential
            or transport is not None
            and type(transport) is not httpx.MockTransport
        ):
            raise _denied()
        mode = "LIVE_METADATA_VERIFIED" if transport is None else "OFFLINE_FIXTURE"
        pin = self.case.copy_pin
        for access in (dispatch_access, read_access):
            if (
                access.company_id,
                access.agent_version,
                access.knowledge_binding,
                access.knowledge_scope,
                access.qualification,
            ) != (
                self.case.company_id,
                self.case.agent_version,
                self.case.knowledge_binding,
                self.case.knowledge_scope,
                mode,
            ) or pin is not None and access.configuration_id != pin.configuration_id:
                raise _denied()
        self._dispatch, self._read = dispatch_access, read_access
        self._transport = transport
        self._host_current, self._authorize = host_current, authorize_stage
        self._writer = exclusive_writer
        self._connections = {
            s: str(uuid4()) for s in ("REQUIREMENT_ANALYSIS", "FULL_REPORT_ARTIFACT")
        }
        self._consumed: set[Purpose] = set()
        self._closed = Event()
        self._lock = Lock()

    def close(self) -> None:
        self._closed.set()

    def allowed_in(self, profile: str) -> bool:
        return profile == "test" or profile == "development" and self._transport is None

    @property
    def qualification(self) -> Literal["OFFLINE_FIXTURE", "LIVE_METADATA_VERIFIED"]:
        return self._dispatch.qualification

    @property
    def grant_sha256(self) -> str:
        return digest(self._grant.model_dump(mode="json"))

    def connection_id(self, purpose: Purpose) -> str:
        return self._connections[purpose]

    def _current(self) -> bool:
        return not self._closed.is_set() and self._grant.current() and _ok(self._host_current)

    def permits(
        self,
        operation: V10Operation,
        *,
        actor_id: UUID,
        session_id: UUID,
        membership_id: UUID,
        settings_id: UUID,
        settings_digest: str,
    ) -> bool:
        case = self.case
        return (
            self._current()
            and operation.purpose in self._connections
            and operation.purpose not in self._consumed
            and case.matches_source(operation)
            and (actor_id, membership_id, session_id, settings_id, settings_digest)
            == (
                case.actor_id,
                case.membership_id,
                case.session_id,
                case.settings_id,
                case.settings_digest,
            )
            and (
                operation.scope.company_id,
                operation.scope.case_id,
                operation.goal,
                operation.profile_sha256,
                operation.project_url,
                operation.agent_name,
                operation.knowledge_binding,
                operation.knowledge_scope,
                operation.copy_pin,
            )
            == (
                case.company_id,
                case.case_id,
                case.goal,
                case.profile_sha256,
                case.project_url,
                case.agent_name,
                case.knowledge_binding,
                case.knowledge_scope,
                case.copy_pin,
            )
            and re.fullmatch(r"[a-f0-9]{64}", operation.context_sha256) is not None
        )

    def open(
        self,
        operation: V10Operation,
        *,
        actor_id: UUID,
        session_id: UUID,
        membership_id: UUID,
        settings_id: UUID,
        settings_digest: str,
        current: Callable[[], bool],
        claim: Callable[[], bool],
    ) -> V10DemoExchange:
        if not self.permits(
            operation,
            actor_id=actor_id,
            session_id=session_id,
            membership_id=membership_id,
            settings_id=settings_id,
            settings_digest=settings_digest,
        ):
            raise _denied()
        return V10DemoExchange(self, operation, current, claim)


class V10DemoExchange:
    def __init__(
        self,
        receiver: V10DemoReceiver,
        operation: V10Operation,
        current: Callable[[], bool],
        claim: Callable[[], bool],
    ) -> None:
        self._receiver, self._operation = receiver, operation
        self._current_case, self._claim_slot = current, claim
        self._proved_claim = False
        self._sender = V10ReportTransport(operation, self)
        self._verified_original: V10Original | None = None

    def current(self, operation: V10Operation | None = None) -> bool:
        return (
            (operation is None or operation == self._operation)
            and self._receiver._current()
            and _ok(self._current_case)
        )

    def report_save_lease_current(self, candidate: V10Original | None = None) -> bool:
        """The save transaction checks the case itself. Ask the issuer about this file only."""
        original = self._verified_original
        if (original is None or (candidate is not None and candidate != original)
                or not self._proved_claim
                or self._operation.purpose != "FULL_REPORT_ARTIFACT"):
            return False
        deadline = self._sender.receipt_deadline(original)
        if deadline is None:
            return False
        receiver = self._receiver
        deadline = min(deadline, time.monotonic() + receiver._grant.expires - time.time())
        complete = Event()
        allowed = False

        def prove() -> None:
            nonlocal allowed
            # Host callbacks have no database session. Even a blocked private channel write
            # must not hold the save transaction beyond the dispatch or lease deadline.
            context = _save_proof_deadline.set(deadline)
            try:
                allowed = (receiver._current() and time.monotonic() < deadline
                           and _ok(lambda: receiver._writer(
                               self._operation, original.response_id, original.reference,
                           ))
                           and receiver._current())
            finally:
                _save_proof_deadline.reset(context)
                complete.set()

        if time.monotonic() >= deadline:
            return False
        Thread(target=prove, daemon=True).start()
        return (complete.wait(max(0, deadline - time.monotonic())) and allowed
                and time.monotonic() < deadline
                and self._sender.receipt_deadline(original) is not None)

    def claim(self, operation: V10Operation) -> bool:
        r = self._receiver
        if not self.current(operation):
            return False
        with r._lock:
            if operation.purpose in r._consumed:
                return False
            r._consumed.add(operation.purpose)
        # A failure or disconnect after this point never replenishes this lease.
        self._proved_claim = (
            _ok(self._claim_slot)
            and self.current(operation)
            and _ok(lambda: r._authorize(operation))
            and self.current(operation)
        )
        return self._proved_claim

    def exclusive_writer(
        self, operation: V10Operation, response_id: str, ref: GeneratedFile
    ) -> bool:
        return (
            self._proved_claim
            and self.current(operation)
            and _ok(lambda: self._receiver._writer(operation, response_id, ref))
            and self.current(operation)
        )

    def send(
        self, profile: ProviderProfile, request: ProviderRequest, *, archive: NativeResponseArchive
    ) -> NativeReceiveResult:
        s = self._operation.scope
        return self._sender(
            profile,
            self._receiver._dispatch,
            request,
            company_id=s.company_id,
            case_id=s.case_id,
            context_version=s.context_version,
            archive=archive,
            transport=self._receiver._transport,
        )

    def read_report(
        self, profile: ProviderProfile, *, archive: NativeResponseArchive, receipt_id: UUID
    ) -> V10Original:
        self._verified_original = None
        original = self._sender.read_report(
            profile,
            self._receiver._read,
            archive=archive,
            receipt_id=receipt_id,
            transport=self._receiver._transport,
        )
        self._verified_original = original
        return original


class V10DemoQuestion(_Private):
    nonce: Digest
    lease: Digest
    action: Literal["STAGE", "EXCLUSIVE_WRITER"]
    purpose: Purpose
    operation_id: UUID
    case_id: UUID
    context_version: int = Field(strict=True, ge=1)
    context_sha256: Digest
    operation_sha256: Digest
    copy_pin_sha256: Digest | None = None
    response_id: str | None = None
    container_id: str | None = None
    file_id: str | None = None
    filename: str | None = None

    @model_serializer(mode="wrap")
    def serialize_question(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        result: dict[str, Any] = handler(self)
        if self.copy_pin_sha256 is None:
            result.pop("copy_pin_sha256", None)
        return result


def _bytes(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _copy_ack(lease: str, pin: NativeFoundryPin) -> bytes:
    acknowledgement = digest({"lease": lease, "copy_pin_sha256": pin.sha256})
    return b"V10_COPY_ACCEPTED " + acknowledgement.encode("ascii") + b"\n"


def _send(channel: Channel, value: object) -> None:
    data = _bytes(value)
    require(0 < len(data) <= MAX_FRAME)
    channel.write(len(data).to_bytes(4, "big") + data)


def _get(channel: Channel, deadline: float) -> dict[str, Any]:
    size = int.from_bytes(exact(channel, 4, deadline), "big")
    require(0 < size <= MAX_FRAME)
    result = json.loads(exact(channel, size, deadline), object_pairs_hook=pairs)
    require(type(result) is dict)
    return dict(result)


def _verify(value: dict[str, Any], key: str) -> dict[str, Any]:
    require(set(value) == {"payload", "signature"} and type(value["payload"]) is dict)
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(
        bytes.fromhex(value["signature"]), _bytes(value["payload"])
    )
    return dict(value["payload"])


@dataclass(frozen=True, repr=False)
class V10DemoHost:
    """Trusted private operator composition, independent of HTTP, the agent and its output.

    qualify reads the *authenticated* SDK account, actual project and private cost ledger.
    attest checks the current operation or independent sole-writer evidence. It returns
    the digest of actual observed evidence, or None. Neither defaults to granting access.
    """

    preflight: Callable[[], None]
    qualify: Callable[[Any, Any], V10DemoGrant]
    attest: Callable[[V10DemoGrant, V10DemoQuestion], str | None]
    signer: Ed25519PrivateKey = field(default_factory=Ed25519PrivateKey.generate, repr=False)

    @property
    def verification_key(self) -> str:
        return self.signer.public_key().public_bytes_raw().hex()

    def _sign(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"payload": payload, "signature": self.signer.sign(_bytes(payload)).hex()}

    def send_grant(self, channel: Channel, nonce: str, grant: V10DemoGrant) -> str:
        require(
            grant.case.source_authorized()
            and grant.current()
            and re.fullmatch(r"[a-f0-9]{64}", nonce)
        )
        payload = {"mode": "SIGNED_IN_V10", "nonce": nonce, "grant": grant.model_dump(mode="json")}
        _send(channel, self._sign(payload))
        lease = hashlib.sha256(_bytes(payload)).hexdigest()
        if grant.case.copy_pin is not None:
            expected = _copy_ack(lease, grant.case.copy_pin)
            require(exact(channel, len(expected), grant.expires) == expected)
        return lease

    def serve_proofs(self, channel: Channel, grant: V10DemoGrant, lease: str) -> None:
        seen: dict[Purpose, tuple[UUID, str]] = {}
        while grant.current() and time.time() < grant.expires:
            if channel.connected(0.25):
                continue
            q = V10DemoQuestion.model_validate(_get(channel, grant.expires))
            pin = grant.case.copy_pin
            require(
                q.lease == lease and q.case_id == grant.case.case_id
                and q.copy_pin_sha256 == (pin.sha256 if pin is not None else None)
            )
            key = (q.operation_id, q.operation_sha256)
            file = (q.response_id, q.container_id, q.file_id, q.filename)
            if q.action == "STAGE":
                require(not any(x is not None for x in file) and q.purpose not in seen)
                seen[q.purpose] = key
            else:
                require(
                    q.purpose == "FULL_REPORT_ARTIFACT"
                    and seen.get(q.purpose) == key
                    and all(isinstance(x, str) and x for x in file)
                )
            observed = self.attest(grant, q)
            verified = (
                isinstance(observed, str)
                and re.fullmatch(r"[a-f0-9]{64}", observed)
                and grant.current()
            )
            proof = {
                "question": q.model_dump(mode="json"),
                "evidence_sha256": observed if verified else None,
            }
            _send(channel, self._sign(proof))


class V10PrivatePeer:
    """A receiver trusts only the public key pinned in its owned PID1 command."""

    def __init__(self, channel: Channel, verification_key: str, plan: HandoffPlan) -> None:
        require(re.fullmatch(r"[a-f0-9]{64}", verification_key))
        self.channel, self.key, self.plan = channel, verification_key, plan
        self._lock = Lock()
        self._revoked = Event()
        self._lease: str | None = None
        self.grant: V10DemoGrant | None = None

    def receive_grant(self, nonce: str) -> V10DemoGrant:
        require(self._lease is None)
        payload = _verify(_get(self.channel, self.plan.authorization_deadline), self.key)
        require(
            set(payload) == {"mode", "nonce", "grant"}
            and payload["nonce"] == nonce
            and payload["mode"] == "SIGNED_IN_V10"
        )
        grant = V10DemoGrant.model_validate(payload["grant"])
        require(grant.case.source_authorized())
        require(
            grant.current()
            and (grant.case.company_id, grant.tenant_id, grant.client_id, grant.expires)
            == (
                self.plan.company_id,
                self.plan.tenant_id,
                self.plan.client_id,
                self.plan.authorization_deadline,
            )
        )
        self._lease = hashlib.sha256(_bytes(payload)).hexdigest()
        self.grant = grant
        return grant

    def acknowledge_copy(self) -> None:
        grant, lease = self.grant, self._lease
        require(grant is not None and lease is not None)
        assert grant is not None and lease is not None
        pin = grant.case.copy_pin
        require(pin is not None and grant.current())
        assert pin is not None
        self.channel.write(_copy_ack(lease, pin))

    @contextmanager
    def _channel_lock(self) -> Iterator[bool]:
        deadline = _save_proof_deadline.get()
        acquired = (self._lock.acquire() if deadline is None else
                    self._lock.acquire(timeout=max(0, deadline - time.monotonic())))
        try:
            yield acquired and (deadline is None or time.monotonic() < deadline)
        finally:
            if acquired:
                self._lock.release()

    def connected(self, timeout: float) -> bool:
        with self._channel_lock() as acquired:
            if not acquired or self._revoked.is_set():
                return False
            deadline = _save_proof_deadline.get()
            if deadline is not None:
                timeout = min(timeout, max(0, deadline - time.monotonic()))
            return self.channel.connected(timeout)

    def _attest(
        self, op: V10Operation, response_id: str | None, file: GeneratedFile | None
    ) -> bool:
        grant = self.grant
        if self._revoked.is_set() or self._lease is None or grant is None or not grant.current():
            return False
        pin = op.copy_pin
        if pin != grant.case.copy_pin or not grant.case.matches_source(op):
            return False
        operation = asdict(op)
        if op.source_byte_count is None:
            operation.pop("source_byte_count")
        if pin is None:
            operation.pop("copy_pin")
        else:
            operation["copy_pin"] = pin.model_dump(mode="json")
        op_digest = hashlib.sha256(
            json.dumps(
                operation, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False
            ).encode()
        ).hexdigest()
        question = V10DemoQuestion(
            nonce=secrets.token_hex(32),
            lease=self._lease,
            action="STAGE" if file is None else "EXCLUSIVE_WRITER",
            purpose=op.purpose,
            operation_id=op.scope.operation_id,
            case_id=op.scope.case_id,
            context_version=op.scope.context_version,
            context_sha256=op.context_sha256,
            operation_sha256=op_digest,
            copy_pin_sha256=pin.sha256 if pin is not None else None,
            response_id=response_id,
            container_id=file.container_id if file else None,
            file_id=file.file_id if file else None,
            filename=file.filename if file else None,
        )
        value = question.model_dump(mode="json")
        with self._channel_lock() as acquired:
            try:
                if not acquired or self._revoked.is_set():
                    return False
                _send(self.channel, value)
                reply_by = grant.expires
                deadline = _save_proof_deadline.get()
                if deadline is not None:
                    remaining = deadline - time.monotonic()
                    require(remaining > 0)
                    reply_by = min(reply_by, time.time() + remaining)
                result = _verify(_get(self.channel, reply_by), self.key)
                require(
                    set(result) == {"question", "evidence_sha256"} and result["question"] == value
                )
                evidence = result["evidence_sha256"]
                if evidence is None:
                    return False
                require(type(evidence) is str and re.fullmatch(r"[a-f0-9]{64}", evidence))
                return grant.current() and (deadline is None or time.monotonic() < deadline)
            except Exception:
                self._revoked.set()
                return False

    def authorize_stage(self, operation: V10Operation) -> bool:
        return self._attest(operation, None, None)

    def exclusive_writer(
        self, operation: V10Operation, response_id: str, file: GeneratedFile
    ) -> bool:
        return self._attest(operation, response_id, file)
