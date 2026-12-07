import io
import json
import threading
import unittest
import zipfile
from inspect import signature
from dataclasses import replace
from email.message import Message
from unittest.mock import Mock, patch

from azure.core.exceptions import ClientAuthenticationError
from azure.functions import HttpRequest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

from authoring import compile_report
from function_app import AuthoringService, AzureWriter, Profile, TOOL, app, check_caller, dispatch, mcp
from receipt import (
    BlobReader, CurrentAuthority, Denied, Grant, Receipt, Verifier, canonical, decode, digest, encode,
    observe_authenticated_response, signed_bytes, strict_json, tool_output,
)


SOURCE = b"quarter,stream,count\nQ1,East,12\nQ1,West,4\nQ2,East,3\n"
DESIGN = {"title": "Quarterly Volume", "table": "Activity", "columns": [
    {"name": "quarter", "type": "text"}, {"name": "stream", "type": "text"},
    {"name": "count", "type": "integer"}], "measure": {"name": "Total Volume", "sum": "count"},
    "visuals": [{"kind": "card", "categories": []},
                {"kind": "stacked_column", "categories": ["quarter", "stream"]},
                {"kind": "matrix", "categories": ["stream", "quarter"]}]}
PROFILE = Profile("test-tenant", "test-project-principal", "test-audience", "test-writer", "a" * 64, 50_000)


def sign_message(key, message):
    r, s = decode_dss_signature(key.sign(message, ec.ECDSA(hashes.SHA256())))
    return r.to_bytes(32, "big") + s.to_bytes(32, "big")


def key():
    return ec.generate_private_key(ec.SECP256R1())


class AzureRegistrationTests(unittest.TestCase):
    def test_http_trigger_argument_matches_handler(self):
        (function,) = app.get_functions()
        trigger = function.get_trigger().get_dict_repr()
        self.assertEqual(trigger["type"], "httpTrigger")
        self.assertEqual(list(signature(function.get_user_function()).parameters), [trigger["name"]])


class CompilerTests(unittest.TestCase):
    def test_dynamic_editable_structure_and_bindings(self):
        output = compile_report(SOURCE, DESIGN, 50_000)
        self.assertEqual(output, compile_report(SOURCE, DESIGN, 50_000))
        with zipfile.ZipFile(io.BytesIO(output)) as archive:
            project = json.loads(archive.read("Report.pbip"))
            report = project["artifacts"][0]["report"]["path"]
            model = json.loads(archive.read("Report.SemanticModel/model.bim"))
            self.assertEqual(model["compatibilityLevel"], 1606)
            table = model["model"]["tables"][0]
            self.assertEqual(table["name"], DESIGN["table"])
            self.assertEqual(table["measures"][0]["expression"], "SUM('Activity'[count])")
            self.assertIn('Binary.FromText("UTE="', "\n".join(table["partitions"][0]["source"]["expression"]))
            matrix_path = f"{report}/definition/pages/reportPage/visuals/visual02/visual.json"
            visual = json.loads(archive.read(matrix_path))["visual"]
            state = visual["query"]["queryState"]
            self.assertEqual(state["Columns"]["projections"][0]["nativeQueryRef"], "quarter")

    def test_untrusted_text_encoded_as_data(self):
        source = b'quarter,stream,count\n"Web.Contents(""https://example.test"")",East,1\n'
        with zipfile.ZipFile(io.BytesIO(compile_report(source, DESIGN, 50_000))) as archive:
            body = archive.read("Report.SemanticModel/model.bim")
            self.assertNotIn(b"Web.Contents", body)
            self.assertIn(b"Binary.FromText", body)

    def test_unsupported_design_and_invalid_source_rejected(self):
        with self.assertRaises(Denied):
            compile_report(SOURCE, {**DESIGN, "table": "Activity'[bad]"}, 50_000)
        with self.assertRaises(Denied):
            compile_report(SOURCE, {**DESIGN, "visuals": [{"kind": "pie", "categories": []}]}, 50_000)
        with self.assertRaises(Denied):
            compile_report(SOURCE.replace(b"East,12", b"East,0xC"), DESIGN, 50_000)
        with self.assertRaises(Denied):
            compile_report(SOURCE, DESIGN, 1)
        with self.assertRaises(Denied):
            compile_report(b'quarter,stream,count\n"unterminated', DESIGN, 50_000)


class AuthoringTests(unittest.TestCase):
    def setUp(self):
        self.now = 10
        self.grant = Grant("1" * 64, "2" * 64, "3" * 64, digest(SOURCE), PROFILE.agent_pin,
                           PROFILE.writer, 9, 20, 50_000)
        self.issuer = key()
        self.writer = key()
        self.observer = key()
        self.objects = {}
        self.claims = set()
        self.service = AuthoringService(PROFILE, self.issuer.public_key(), self.claim_operation, self.put_original,
                                        lambda message: sign_message(self.writer, message), lambda: self.now)

    def claim_operation(self, operation):
        if operation in self.claims:
            raise Denied("Existing claim")
        self.claims.add(operation)

    def put_original(self, name, content):
        if name in self.objects:
            raise Denied("Existing object")
        self.objects[name] = content
        return '"fixture-etag"', "fixture-request"

    def arguments(self, grant=None):
        grant = grant or self.grant
        signature = sign_message(self.issuer, signed_bytes(b"grant", grant))
        return {"grant": json.loads(canonical(grant)), "grant_signature": encode(signature),
                "source_csv": encode(SOURCE), "design": DESIGN}

    def call(self, arguments=None):
        return dispatch(self.service, {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                       "params": {"name": TOOL, "arguments": arguments or self.arguments()}})

    def test_signed_admission_create_only_and_no_replayed_receipt(self):
        reply = self.call()
        output = strict_json(reply["result"]["content"][0]["text"])
        self.assertEqual(output["receipt"]["sha256"], digest(self.objects[self.grant.object_name]))
        with self.assertRaises(Denied):
            self.call()
        self.assertEqual(len(self.objects), 1)

    def test_active_contention_rejected(self):
        entered = threading.Event()
        release = threading.Event()
        result = []

        def slow_put(name, content):
            entered.set()
            release.wait(5)
            return self.put_original(name, content)

        self.service.put_original = slow_put
        thread = threading.Thread(target=lambda: result.append(self.call()))
        thread.start()
        try:
            self.assertTrue(entered.wait(5))
            with self.assertRaises(Denied):
                self.call()
        finally:
            release.set()
            thread.join(5)
        self.assertEqual(len(result), 1)

    def test_bad_admission_signature_pin_expiry_and_source(self):
        mutations = [
            {**self.arguments(), "grant_signature": encode(b"x" * 64)},
            self.arguments(replace(self.grant, agent_pin="b" * 64)),
            self.arguments(replace(self.grant, writer="other")),
            self.arguments(replace(self.grant, expires=10)),
            {**self.arguments(), "source_csv": encode(b"not the admitted data")},
        ]
        for arguments in mutations:
            with self.subTest(arguments=arguments), self.assertRaises(Denied):
                self.call(arguments)
        self.assertFalse(self.objects)

    def test_uncertain_write_emits_no_receipt_and_is_not_retried(self):
        def uncertain_put(name, content):
            self.put_original(name, content)
            raise TimeoutError

        self.service.put_original = uncertain_put
        self.service.signer = Mock()
        with self.assertRaises(TimeoutError):
            self.call()
        self.service.signer.assert_not_called()
        self.service.put_original = Mock()
        with self.assertRaises(Denied):
            self.call()
        self.service.put_original.assert_not_called()

    def test_restart_after_uncertain_original_without_stored_bytes_cannot_retry(self):
        self.service.put_original = Mock(side_effect=TimeoutError)
        with self.assertRaises(TimeoutError):
            self.call()
        self.assertFalse(self.objects)
        new_writer = Mock()
        new_signer = Mock()
        self.service = AuthoringService(PROFILE, self.issuer.public_key(), self.claim_operation, new_writer,
                                        new_signer, lambda: self.now)
        with self.assertRaises(Denied):
            self.call()
        new_writer.assert_not_called()
        new_signer.assert_not_called()

    def test_uncertain_claim_never_attempts_original(self):
        def uncertain_claim(operation):
            self.claim_operation(operation)
            raise TimeoutError

        self.service.claim_operation = uncertain_claim
        self.service.put_original = Mock()
        with self.assertRaises(TimeoutError):
            self.call()
        self.service.put_original.assert_not_called()

    def test_restart_cannot_overwrite_or_sign_an_existing_original(self):
        self.call()
        new_signer = Mock()
        new_writer = Mock()
        self.service = AuthoringService(PROFILE, self.issuer.public_key(), self.claim_operation, new_writer,
                                        new_signer, lambda: self.now)
        with self.assertRaises(Denied):
            self.call()
        new_signer.assert_not_called()
        new_writer.assert_not_called()
        self.assertEqual(len(self.objects), 1)

    def test_signing_failure_does_not_issue_another_write(self):
        original_put = Mock(side_effect=self.put_original)
        self.service.put_original = original_put
        self.service.signer = Mock(side_effect=TimeoutError)
        with self.assertRaises(TimeoutError):
            self.call()
        with self.assertRaises(Denied):
            self.call()
        original_put.assert_called_once()
        self.service.signer.assert_called_once()

    def test_compiler_rejection_emits_no_write(self):
        arguments = {**self.arguments(), "design": {**DESIGN, "source": "unsupported"}}
        with self.assertRaises(Denied):
            self.call(arguments)
        self.assertFalse(self.objects)

    def test_wrong_caller_and_duplicate_claim(self):
        def principal(caller, claims=()):
            return encode(json.dumps({"auth_typ": "aad", "claims": [
                {"typ": "oid", "val": caller}, {"typ": "tid", "val": PROFILE.tenant},
                {"typ": "aud", "val": PROFILE.audience}, *claims,
            ]}).encode())

        check_caller(principal(PROFILE.caller), PROFILE)
        with self.assertRaises(Denied):
            check_caller(principal("alternate"), PROFILE)
        with self.assertRaises(Denied):
            check_caller(principal(PROFILE.caller, [{"typ": "tid", "val": PROFILE.tenant}]), PROFILE)

    def http_request(self, parameters):
        auth = encode(json.dumps({"auth_typ": "aad", "claims": [
            {"typ": "oid", "val": PROFILE.caller}, {"typ": "tid", "val": PROFILE.tenant},
            {"typ": "aud", "val": PROFILE.audience},
        ]}).encode())
        payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": TOOL, "arguments": parameters}}
        return HttpRequest("POST", "https://authoring.example.test/api/mcp",
                           headers={"X-MS-CLIENT-PRINCIPAL": auth}, body=json.dumps(payload).encode())

    def test_malformed_signed_csv_gets_sanitized_rejection(self):
        malformed = b'quarter,stream,count\n"unterminated'
        grant = replace(self.grant, source_digest=digest(malformed))
        request = self.http_request({**self.arguments(grant), "source_csv": encode(malformed)})
        with patch("function_app._service", self.service):
            response = mcp(request)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_body(), b"Authoring request rejected")
        self.assertFalse(self.claims)

    def test_unavailable_writer_authentication_gets_sanitized_failure(self):
        self.service.claim_operation = Mock(side_effect=ClientAuthenticationError("private provider error"))
        self.service.put_original = Mock()
        with patch("function_app._service", self.service):
            response = mcp(self.http_request(self.arguments()))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_body(), b"Authoring unavailable")
        self.service.put_original.assert_not_called()

    def proof(self):
        output = strict_json(self.call()["result"]["content"][0]["text"])
        content = self.objects[self.grant.object_name]
        receipt = Receipt(self.grant, "fixture-request", '"fixture-etag"', self.now, len(content), digest(content))
        signature = decode(output["signature"])
        response = self.provider_response(receipt, signature)
        observation = self.observe(response, receipt, signature)
        observation_signature = sign_message(self.observer, signed_bytes(b"observer", observation))
        authority = CurrentAuthority(frozenset({PROFILE.writer}), "fixture-reader", True, True, PROFILE.agent_pin)
        proof = dict(grant=self.grant, receipt=receipt, receipt_signature=signature, observation=observation,
                     observation_signature=observation_signature, response_id="response01", tool_item_id="item01")
        return content, authority, proof

    def provider_response(self, receipt, signature):
        return {"id": "response01", "status": "completed", "agent_reference": {"name": "fixture", "version": "4"},
                "output": [{"id": "item01", "type": "mcp_call", "server_label": "fixture",
                            "name": TOOL, "status": "completed",
                            "output": json.dumps(tool_output(receipt, signature))}]}

    def observe(self, response, receipt, signature):
        return observe_authenticated_response(self.grant, json.dumps(response).encode(), receipt, signature,
                                              self.now, {"name": "fixture", "version": "4"}, "fixture", TOOL)

    def verifier(self, read_authority, read_object):
        return Verifier(self.writer.public_key(), self.observer.public_key(), "fixture-reader",
                        lambda: self.now, read_authority, read_object)

    def test_independent_proof_original_bytes_and_save_recheck(self):
        content, authority, proof = self.proof()
        read_authority = Mock(return_value=authority)
        read_object = Mock(return_value=('"fixture-etag"', content))
        verifier = self.verifier(read_authority, read_object)
        self.assertEqual(verifier.read_original(**proof), content)
        read_object.assert_called_once_with(self.grant.object_name, '"fixture-etag"', len(content))
        verifier.before_commit(content, **proof)
        read_authority.return_value = replace(authority, writers=frozenset())
        with self.assertRaises(Denied):
            verifier.before_commit(content, **proof)

    def test_alternate_writer_case_and_reader_denied_before_read(self):
        content, authority, proof = self.proof()
        read_object = Mock(return_value=('"fixture-etag"', content))
        fixtures = [replace(authority, writers=frozenset({PROFILE.writer, "other"})),
                    replace(authority, case_active=False), replace(authority, operation_active=False),
                    replace(authority, reader=PROFILE.writer), replace(authority, agent_pin="b" * 64)]
        for wrong in fixtures:
            with self.subTest(wrong=wrong), self.assertRaises(Denied):
                self.verifier(lambda _: wrong, read_object).read_original(**proof)
        read_object.assert_not_called()

    def test_authority_withdrawn_during_read_rejects_protected_save(self):
        content, authority, proof = self.proof()
        revoked = replace(authority, operation_active=False)
        read_authority = Mock(side_effect=[authority, revoked])
        read_object = Mock(return_value=('"fixture-etag"', content))
        with self.assertRaises(Denied):
            self.verifier(read_authority, read_object).before_commit(content, **proof)
        read_object.assert_called_once()
        self.assertEqual(read_authority.call_count, 2)

    def test_wrong_run_case_expired_forged_or_substituted_bytes(self):
        content, authority, proof = self.proof()
        read_object = Mock(return_value=('"fixture-etag"', content))
        verifier = self.verifier(lambda _: authority, read_object)
        changes = [{"response_id": "different"}, {"tool_item_id": "different"},
                   {"grant": replace(self.grant, case_context="b" * 64)},
                   {"receipt_signature": b"x" * 64}, {"observation_signature": b"x" * 64}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(Denied):
                verifier.read_original(**{**proof, **change})
        read_object.assert_not_called()
        read_object.return_value = ('"fixture-etag"', b"X" + content[1:])
        with self.assertRaises(Denied):
            verifier.before_commit(content, **proof)
        self.now = 20
        with self.assertRaises(Denied):
            verifier.read_original(**proof)

    def test_second_call_or_echo_cannot_prove_origin(self):
        _, _, proof = self.proof()
        receipt = proof["receipt"]
        signature = proof["receipt_signature"]
        response = self.provider_response(receipt, signature)
        response["output"].append(response["output"][0])
        with self.assertRaises(Denied):
            self.observe(response, receipt, signature)
        response["output"] = [{"type": "message", "output": response["output"][0]["output"]}]
        with self.assertRaises(Denied):
            self.observe(response, receipt, signature)
        with self.assertRaises(Denied):
            strict_json(b'{"type":"mcp_call","type":"message"}')


    def test_unknown_roles_tools_and_duplicate_native_ids_rejected(self):
        _, _, proof = self.proof()
        receipt = proof["receipt"]
        signature = proof["receipt_signature"]
        catalogue = {"type": "mcp_list_tools", "id": "catalogue", "server_label": "fixture",
                     "tools": [{"name": TOOL}]}
        response = self.provider_response(receipt, signature)
        response["output"].insert(0, catalogue)
        self.assertEqual(self.observe(response, receipt, signature).tool_item_id, "item01")
        extras = [
            {"type": "message", "id": "wrong-role", "role": "developer", "status": "completed"},
            {**catalogue, "server_label": "foreign"},
            {**catalogue, "tools": [{"name": "foreign"}]},
            {"type": "reasoning", "id": "item01"},
            {"type": "message", "id": "wrong-response", "role": "assistant", "status": "completed",
             "response_id": "other"},
        ]
        for item in extras:
            response = self.provider_response(receipt, signature)
            response["output"].insert(0, item)
            with self.subTest(item=item), self.assertRaises(Denied):
                self.observe(response, receipt, signature)


class AzureProtocolTests(unittest.TestCase):
    def test_conditional_blob_put_is_exactly_one_request(self):
        writer = AzureWriter(Mock(), "testaccount.blob.core.windows.net",
                             "testvault.vault.azure.net", "/keys/test-key/" + "a" * 32)
        headers = Message()
        headers["ETag"] = '"etag01"'
        headers["x-ms-request-id"] = "request01"
        with patch.object(writer, "request", return_value=(headers, b"")) as request:
            self.assertEqual(writer.put_original("1" * 64 + ".zip", b"archive"), ('"etag01"', "request01"))
        request.assert_called_once()
        _, method, path, _, sent_headers, content, status, maximum = request.call_args.args
        self.assertEqual((method, path, content, status, maximum), ("PUT", "/maintenance/" + "1" * 64 + ".zip",
                                                                   b"archive", 201, 0))
        self.assertEqual(sent_headers["If-None-Match"], "*")


    def test_claim_uses_same_create_only_container_and_has_no_content(self):
        writer = AzureWriter(Mock(), "testaccount.blob.core.windows.net",
                             "testvault.vault.azure.net", "/keys/test-key/" + "a" * 32)
        with patch.object(writer, "create_blob") as create:
            writer.claim_operation("1" * 64)
        create.assert_called_once_with("/maintenance/claims/" + "1" * 64, b"", "application/octet-stream")

    def test_read_uses_exact_etag_and_rejects_ambiguous_or_changed_transfer(self):
        connection = Mock()
        response = connection.getresponse.return_value
        headers = Message()
        headers["ETag"] = '"etag01"'
        headers["Content-Length"] = "7"
        response.headers = headers
        response.status = 200
        response.read.return_value = b"archive"
        credential = Mock()
        credential.get_token.return_value.token = "synthetic"
        reader = BlobReader(credential, "testaccount.blob.core.windows.net")
        with patch("receipt.http.client.HTTPSConnection", return_value=connection):
            self.assertEqual(reader.read_original("1" * 64 + ".zip", '"etag01"', 7), ('"etag01"', b"archive"))
            response.read.assert_called_once_with(8)
            request = connection.request
            request.assert_called_once()
            self.assertEqual(request.call_args.kwargs["headers"]["If-Match"], '"etag01"')
            response.read.return_value = b"short"
            with self.assertRaises(Denied):
                reader.read_original("1" * 64 + ".zip", '"etag01"', 7)
            for name, value in [("ETag", '"etag01"'), ("Content-Length", "7"),
                                ("Content-Encoding", "gzip"), ("Transfer-Encoding", "chunked")]:
                response.read.reset_mock()
                copy = Message()
                for item in headers.items():
                    copy[item[0]] = item[1]
                copy[name] = value
                response.headers = copy
                with self.subTest(name=name), self.assertRaises(Denied):
                    reader.read_original("1" * 64 + ".zip", '"etag01"', 7)
                response.read.assert_not_called()


if __name__ == "__main__":
    unittest.main()
