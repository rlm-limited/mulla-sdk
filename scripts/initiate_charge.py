"""Send a direct charge (USSD push) to a phone and optionally wait for the outcome

    uv run python scripts/initiate_charge.py --phone 0788123456 --amount 100 --wait
    uv run python scripts/initiate_charge.py               # uses MULLA_TEST_PHONE / MULLA_TEST_AMOUNT

The provider is detected from the number (078/079 -> MTN_RW, 072/073 -> AIRTEL_RW) unless --provider is given.
THIS MOVES REAL MONEY on a live account.
"""

from uuid import uuid4

from _common import base_parser, build_client, die, env, env_float, run, show, show_response, to_jsonable

from mulla import normalize_msisdn, resolve_provider, wait_for_charge
from mulla.api.charges import initiate_charge
from mulla.models import InitiateChargeBody


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("--phone", default=None, help="Payer phone (default MULLA_TEST_PHONE)")
    parser.add_argument("--amount", type=float, default=None, help="Amount (default MULLA_TEST_AMOUNT)")
    parser.add_argument("--provider", default=None, help="auto | MTN_RW | AIRTEL_RW (default MULLA_TEST_PROVIDER)")
    parser.add_argument("--currency", default=None, help="Default MULLA_CURRENCY or RWF")
    parser.add_argument("--reason", default="Mulla SDK test charge")
    parser.add_argument("--reference", default=None, help="Idempotency key / metadata reference (default: new UUID)")
    parser.add_argument("--wait", action="store_true", help="Poll until the charge is no longer PENDING")
    args = parser.parse_args()

    client = build_client()
    phone = args.phone or env("MULLA_TEST_PHONE")
    if not phone:
        die("pass --phone or set MULLA_TEST_PHONE")
    amount = args.amount if args.amount is not None else env_float("MULLA_TEST_AMOUNT", 100)
    amount = int(amount) if float(amount).is_integer() else amount

    phone_number = normalize_msisdn(phone)
    provider = resolve_provider(phone_number, args.provider or env("MULLA_TEST_PROVIDER", "auto"))
    reference = args.reference or str(uuid4())

    body = InitiateChargeBody(
        provider=provider,
        amount=amount,
        phone_number=phone_number,
        currency=args.currency or env("MULLA_CURRENCY", "RWF"),
        reason=args.reason,
        metadata={"reference": reference, "source": "mulla-sdk/scripts/initiate_charge.py"},
    )
    show("request body", body.to_dict())
    print(f"idempotency key: {reference}")

    response = initiate_charge.sync_detailed(client=client, body=body, idempotency_key=reference)
    show_response("POST /v1/charges/initiate", response, raw=args.raw)
    if not response.ok or response.parsed is None:
        return 1

    charge = response.parsed
    show("charge", to_jsonable(charge))
    print(f"\ncharge id: {charge.id}  status: {charge.status}")
    if not charge.id:
        print("Could not find the charge id in the response - rerun with --raw and update models/charge.py.")
        return 1

    if not args.wait:
        print(f"Approve the prompt on {phone_number}, then: uv run python scripts/get_charge.py {charge.id}")
        return 0

    interval = env_float("MULLA_POLL_INTERVAL", 5)
    timeout = env_float("MULLA_POLL_TIMEOUT", 180)
    print(f"\nWaiting up to {timeout:.0f}s for the payer to approve on {phone_number} ...")
    final = wait_for_charge(
        client, charge.id, interval=interval, timeout=timeout, on_poll=lambda c: print(f"  status: {c.status}")
    )
    show("final charge", to_jsonable(final))
    if final.is_successful:
        print("\nRESULT: SUCCESSFUL")
        return 0
    print(f"\nRESULT: {final.status}{' (timed out waiting)' if not final.is_terminal else ''}")
    return 2


if __name__ == "__main__":
    run(main)
