import asyncio
import uuid

import pytest

from mulla import ChargeStatus, MullaAPIError, Provider, UnexpectedStatus
from mulla.api.charges import get_charge, initiate_charge, list_charges
from mulla.models import BillingDetails, CustomerRef, InitiateChargeBody, ShippingDetails

from .conftest import json_response


def _body(**overrides):
    fields = dict(provider=Provider.MTN_RW, amount=1000, phone_number="250788000000")
    fields.update(overrides)
    return InitiateChargeBody(**fields)


def test_initiate_charge_request(make_client):
    client, rec = make_client(lambda r: json_response(201, {"data": {"id": "ch_1", "status": "PENDING"}}))

    body = _body(
        reason="Order 1001",
        billing_details=BillingDetails(name="Jean Uwimana"),
        shipping_details=ShippingDetails(city="Kigali"),
        metadata={"refid": "abc"},
        customer=CustomerRef(id="cus_1"),
    )
    charge = initiate_charge.sync(client=client, body=body, idempotency_key="refid-1")

    assert rec.last.method == "POST"
    assert rec.last.url.path == "/v1/charges/initiate"
    assert rec.last.headers["x-idempotency-key"] == "refid-1"
    assert rec.last_json() == {
        "provider": "MTN_RW",
        "amount": 1000,
        "phone_number": "250788000000",
        "currency": "RWF",
        "reason": "Order 1001",
        "billing_details": {"name": "Jean Uwimana"},
        "shipping_details": {"city": "Kigali"},
        "metadata": {"refid": "abc"},
        "customer": {"id": "cus_1"},
    }
    assert charge.id == "ch_1"
    assert charge.status is ChargeStatus.PENDING
    assert not charge.is_terminal


def test_unset_fields_are_omitted_and_idempotency_defaults_to_uuid(make_client):
    client, rec = make_client(lambda r: json_response(200, {"id": "ch_2"}))
    initiate_charge.sync(client=client, body=_body())

    assert set(rec.last_json()) == {"provider", "amount", "phone_number", "currency"}
    uuid.UUID(rec.last.headers["x-idempotency-key"])  # a valid UUID was generated


def test_body_round_trip():
    body = _body(metadata={"a": 1}, billing_details=BillingDetails(name="J"))
    assert InitiateChargeBody.from_dict(body.to_dict()).to_dict() == body.to_dict()


@pytest.mark.parametrize(
    "payload",
    [
        {"data": {"id": "ch_9", "status": "SUCCESSFUL", "amount": 500}},
        {"id": "ch_9", "status": "SUCCESSFUL", "amount": 500},
        {"success": True, "message": "ok", "data": {"charge": {"_id": "ch_9", "status": "successful", "amount": 500}}},
    ],
)
def test_get_charge_unwraps_envelopes(make_client, payload):
    client, rec = make_client(lambda r: json_response(200, payload))
    charge = get_charge.sync(client=client, charge_id="ch_9")

    assert rec.last.url.path == "/v1/charges/ch_9"
    assert charge.id == "ch_9"
    assert charge.status is ChargeStatus.SUCCESSFUL
    assert charge.is_successful and charge.is_terminal
    assert charge.amount == 500


def test_unknown_fields_and_status_are_kept(make_client):
    client, _ = make_client(lambda r: json_response(200, {"id": "c", "status": "REVERSED", "fee": 12}))
    charge = get_charge.sync(client=client, charge_id="c")
    assert charge.status == "REVERSED"
    assert not charge.is_terminal
    assert charge["fee"] == 12
    assert charge.to_dict() == {"id": "c", "status": "REVERSED", "fee": 12}


def test_path_param_is_encoded(make_client):
    client, rec = make_client(lambda r: json_response(200, {"id": "a/b"}))
    get_charge.sync(client=client, charge_id="a/b")
    assert rec.last.url.raw_path == b"/v1/charges/a%2Fb"


def test_list_charges_query_and_page(make_client):
    payload = {"data": {"items": [{"id": "1", "status": "FAILED"}, {"id": "2", "status": "EXPIRED"}], "total": 2}}
    client, rec = make_client(lambda r: json_response(200, payload))

    page = list_charges.sync(client=client, status=ChargeStatus.PENDING, sort_direction="DESC", limit=2)

    assert dict(rec.last.url.params) == {"status": "PENDING", "sortDirection": "DESC", "limit": "2"}
    assert [c.id for c in page] == ["1", "2"]
    assert page.meta == {"total": 2}


def test_list_charges_plain_list_with_meta(make_client):
    payload = {"data": [{"id": "1"}], "meta": {"page": 1}}
    client, _ = make_client(lambda r: json_response(200, payload))
    page = list_charges.sync(client=client)
    assert len(page) == 1 and page.meta == {"meta": {"page": 1}}


def test_api_error_is_raised_by_sync_and_carried_by_detailed(make_client):
    client, _ = make_client(lambda r: json_response(422, {"message": ["amount must be positive", "bad phone"]}))

    response = initiate_charge.sync_detailed(client=client, body=_body(amount=-1))
    assert not response.ok
    assert response.parsed is None
    assert response.error.status_code == 422
    assert response.error.message == "amount must be positive; bad phone"

    with pytest.raises(MullaAPIError) as excinfo:
        initiate_charge.sync(client=client, body=_body(amount=-1))
    assert excinfo.value.status_code == 422


def test_non_json_error_body(make_client):
    import httpx

    client, _ = make_client(lambda r: httpx.Response(502, text="Bad Gateway from proxy"))
    with pytest.raises(MullaAPIError, match="Bad Gateway from proxy"):
        get_charge.sync(client=client, charge_id="x")


def test_raise_on_unexpected_status(make_client):
    client, _ = make_client(lambda r: json_response(401, {"message": "nope"}), raise_on_unexpected_status=True)
    with pytest.raises(UnexpectedStatus):
        get_charge.sync_detailed(client=client, charge_id="x")


def test_async_variants(make_client):
    client, rec = make_client(lambda r: json_response(200, {"data": {"id": "ch_a", "status": "PENDING"}}))

    async def go():
        created = await initiate_charge.asyncio(client=client, body=_body(), idempotency_key="k")
        fetched = await get_charge.asyncio(client=client, charge_id="ch_a")
        return created, fetched

    created, fetched = asyncio.run(go())
    assert created.id == fetched.id == "ch_a"
    assert rec.requests[0].headers["x-idempotency-key"] == "k"
