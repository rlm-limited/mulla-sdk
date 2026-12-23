"""The Charge model against the shape the live gateway returned on 2026-12-23 (phone number sanitized)"""

from mulla import ChargeStatus, Provider
from mulla.models import Charge, Page

LIVE_LIST_RESPONSE = {
    "data": [
        {
            "id": "9bebbfe0-4497-463f-b7a2-66a1e1d90501",
            "reference": "CHG235006683886",
            "amount": 100,
            "fee_amount": 3,
            "net_amount": 103,
            "currency": "RWF",
            "phone_number": "+250780000000",
            "provider": "MTN_RW",
            "status": "PENDING",
            "reason": "Mulla SDK test charge",
            "application": None,
            "additional_fee": None,
            "notes": None,
            "billing_details": None,
            "shipping_details": None,
            "metadata": {"source": "test", "reference": "7a8870d4", "charge_customers_for_charges": True},
            "failure_code": None,
            "failure_message": None,
            "gateway_response": None,
            "expires_at": "2026-12-23T08:59:40.169Z",
            "created_at": "2026-12-23T08:49:40.169Z",
        }
    ],
    "total": 1,
    "page": 1,
    "limit": 3,
    "total_pages": 1,
}


def test_live_list_shape():
    page = Page.from_payload(LIVE_LIST_RESPONSE, Charge.from_dict)
    assert page.meta == {"total": 1, "page": 1, "limit": 3, "total_pages": 1}

    charge = page.items[0]
    assert charge.id == "9bebbfe0-4497-463f-b7a2-66a1e1d90501"
    assert charge.reference == "CHG235006683886"
    assert charge.status is ChargeStatus.PENDING and not charge.is_terminal
    assert charge.provider is Provider.MTN_RW
    assert (charge.amount, charge.fee_amount, charge.net_amount) == (100, 3, 103)
    assert charge.failure_code is None and charge.failure_message is None
    assert charge.expires_at == "2026-12-23T08:59:40.169Z"
    assert charge.metadata["reference"] == "7a8870d4"
    assert set(charge.additional_keys) == {
        "application",
        "additional_fee",
        "notes",
        "billing_details",
        "shipping_details",
    }
    assert charge.to_dict() == LIVE_LIST_RESPONSE["data"][0]
