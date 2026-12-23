"""Live tests against the real Mulla gateway

Skipped unless MULLA_BASE_URL and MULLA_API_SECRET (or MULLA_ACCESS_TOKEN) are set (in the environment or .env). The charge
test also needs MULLA_TEST_PHONE and MULLA_LIVE_CHARGE=1, because it moves real money and waits for
someone to approve the prompt on the phone.
"""

import os
import uuid

import pytest

from mulla import AuthenticatedClient, normalize_msisdn, resolve_provider, wait_for_charge
from mulla.api.charges import initiate_charge, list_charges
from mulla.api.misc import list_currencies
from mulla.models import InitiateChargeBody

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass


def _client() -> AuthenticatedClient:
    if not (os.getenv("MULLA_BASE_URL") and (os.getenv("MULLA_API_SECRET") or os.getenv("MULLA_ACCESS_TOKEN"))):
        pytest.skip("MULLA_BASE_URL / MULLA_API_SECRET not set - skipping live tests")
    return AuthenticatedClient.from_env()


def test_live_read_only():
    client = _client()
    currencies = list_currencies.sync_detailed(client=client, limit=5)
    assert currencies.ok, currencies.error
    charges = list_charges.sync_detailed(client=client, limit=1)
    assert charges.ok, charges.error


def test_live_charge():
    client = _client()
    phone = os.getenv("MULLA_TEST_PHONE", "").strip().strip('"')
    if not phone or os.getenv("MULLA_LIVE_CHARGE") != "1":
        pytest.skip("set MULLA_TEST_PHONE and MULLA_LIVE_CHARGE=1 to run the live charge test")

    msisdn = normalize_msisdn(phone)
    reference = str(uuid.uuid4())
    charge = initiate_charge.sync(
        client=client,
        body=InitiateChargeBody(
            provider=resolve_provider(msisdn, os.getenv("MULLA_TEST_PROVIDER", "auto")),
            amount=int(float(os.getenv("MULLA_TEST_AMOUNT", "100"))),
            phone_number=msisdn,
            currency=os.getenv("MULLA_CURRENCY", "RWF"),
            reason="mulla-sdk live test",
            metadata={"reference": reference},
        ),
        idempotency_key=reference,
    )
    assert charge is not None and charge.id

    final = wait_for_charge(client, charge.id, interval=5, timeout=float(os.getenv("MULLA_POLL_TIMEOUT", "180")))
    assert final.is_terminal, f"charge {charge.id} still {final.status}"
