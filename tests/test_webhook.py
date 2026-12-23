import asyncio
import hashlib
import hmac
import json

import pytest

from mulla import (
    ChargeStatus,
    WebhookHandler,
    WebhookParseError,
    confirm_charge,
    hmac_sha256_verifier,
    parse_webhook,
)

from .conftest import json_response

EVENT = {
    "event": "charge.successful",
    "data": {"id": "ch_1", "status": "SUCCESSFUL", "amount": 1000, "metadata": {"refid": "r1"}},
}


def test_parse_enveloped_event():
    event = parse_webhook(json.dumps(EVENT).encode())
    assert event.event == "charge.successful"
    assert event.charge_id == "ch_1"
    assert event.status is ChargeStatus.SUCCESSFUL
    assert event.metadata == {"refid": "r1"}
    assert event.charge.amount == 1000
    assert event.to_dict() == EVENT


def test_parse_bare_resource_and_input_shapes():
    bare = {"charge_id": "ch_2", "status": "failed"}
    for payload in (json.dumps(bare).encode(), json.dumps(bare), bare):
        event = parse_webhook(payload)
        assert event.charge_id == "ch_2"
        assert event.status is ChargeStatus.FAILED


def test_status_from_event_name():
    event = parse_webhook({"type": "charge.expired", "data": {"id": "ch_3"}})
    assert event.status is ChargeStatus.EXPIRED


@pytest.mark.parametrize("payload", [b"\xff\xfe", b"not json", b"[1, 2]", "42"])
def test_parse_rejects(payload):
    with pytest.raises(WebhookParseError):
        parse_webhook(payload)


def test_handler_accepts_and_rejects():
    seen = []
    handler = WebhookHandler(seen.append)

    ok = handler.handle(json.dumps(EVENT).encode())
    assert ok.ok and ok.status_code == 200 and ok.body == {"status": "ok"}
    assert seen[0].charge_id == "ch_1"

    bad = handler.handle(b"garbage")
    assert not bad.ok and bad.status_code == 400 and bad.event is None
    assert len(seen) == 1


def test_handler_propagates_application_errors():
    def boom(event):
        raise RuntimeError("db down")

    with pytest.raises(RuntimeError):
        WebhookHandler(boom).handle(json.dumps(EVENT))


def test_handler_async():
    seen = []

    async def on_event(event):
        seen.append(event.charge_id)

    handler = WebhookHandler(on_event)
    with pytest.raises(TypeError):
        handler.handle(json.dumps(EVENT))

    result = asyncio.run(handler.ahandle(json.dumps(EVENT)))
    assert result.ok and seen == ["ch_1"]


def test_hmac_verifier_hex_base64_and_prefix():
    import base64

    body = json.dumps(EVENT).encode()
    digest = hmac.new(b"whsec", body, hashlib.sha256).digest()
    verify = hmac_sha256_verifier("whsec", header_name="X-Mulla-Signature")

    assert verify(body, {"x-mulla-signature": digest.hex()})
    assert verify(body, {"X-Mulla-Signature": "sha256=" + digest.hex()})
    assert verify(body, {"x-mulla-signature": base64.b64encode(digest).decode()})
    assert not verify(body, {"x-mulla-signature": "deadbeef"})
    assert not verify(body, {})
    assert not verify(body + b" ", {"x-mulla-signature": digest.hex()})


def test_handler_with_verifier_rejects_unsigned():
    seen = []
    handler = WebhookHandler(seen.append, verify=hmac_sha256_verifier("whsec"))
    body = json.dumps(EVENT).encode()

    rejected = handler.handle(body, {})
    assert rejected.status_code == 401 and not seen

    sig = hmac.new(b"whsec", body, hashlib.sha256).hexdigest()
    accepted = handler.handle(body, {"x-mulla-signature": sig})
    assert accepted.ok and len(seen) == 1


def test_confirm_charge_uses_gateway_status(make_client):
    # The payload claims SUCCESSFUL, the gateway says FAILED: the gateway wins.
    client, rec = make_client(lambda r: json_response(200, {"data": {"id": "ch_1", "status": "FAILED"}}))
    charge = confirm_charge(client, parse_webhook(EVENT))
    assert rec.last.url.path == "/v1/charges/ch_1"
    assert charge.status is ChargeStatus.FAILED


def test_confirm_charge_without_id(make_client):
    client, _ = make_client(lambda r: json_response(200, {}))
    with pytest.raises(WebhookParseError):
        confirm_charge(client, parse_webhook({"event": "ping"}))
