"""Simulate the EVStation top-up flow end to end against Mulla

This is what the future EVStation `external/payments/mulla` plugin will do, step by step:

  1. create a top-up reference (EVStation: TopUpModel.refid)
  2. normalize the MSISDN and detect the provider (MTN_RW / AIRTEL_RW)
  3. initiate a direct charge with idempotency key = refid and metadata = {refid, session_id}
  4. remember charge id -> {refid, session_id, otp} (Mulla's webhook URL is fixed, so no query params)
  5. wait for the outcome - here by polling; in EVStation by the webhook + confirm_charge
  6. map the final status to the top-up result: SUCCESSFUL -> credit balance, anything else -> failed

    uv run python scripts/e2e_topup.py --phone 0788123456 --amount 100

THIS MOVES REAL MONEY on a live account.
"""

import secrets
from uuid import uuid4

from _common import base_parser, build_client, die, env, env_float, run, show, to_jsonable

from mulla import ChargeStatus, normalize_msisdn, resolve_provider, wait_for_charge
from mulla.api.charges import get_charge, initiate_charge
from mulla.models import InitiateChargeBody


def step(n: int, text: str) -> None:
    print(f"\n[{n}] {text}")


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("--phone", default=None, help="Default MULLA_TEST_PHONE")
    parser.add_argument("--amount", type=float, default=None, help="Default MULLA_TEST_AMOUNT")
    parser.add_argument("--provider", default=None, help="auto | MTN_RW | AIRTEL_RW")
    parser.add_argument("--session-id", default=None, help="Fake charging session id (default: random)")
    args = parser.parse_args()

    client = build_client()
    phone = args.phone or env("MULLA_TEST_PHONE")
    if not phone:
        die("pass --phone or set MULLA_TEST_PHONE")
    amount = args.amount if args.amount is not None else env_float("MULLA_TEST_AMOUNT", 100)
    amount = int(amount) if float(amount).is_integer() else amount

    step(1, "Create top-up reference")
    refid = str(uuid4())
    session_id = args.session_id or str(uuid4())
    otp = f"{secrets.randbelow(10**6):06d}"
    print(f"    refid={refid}  session_id={session_id}  otp={otp}")

    step(2, "Normalize MSISDN and detect provider")
    msisdn = normalize_msisdn(phone)
    provider = resolve_provider(msisdn, args.provider or env("MULLA_TEST_PROVIDER", "auto"))
    print(f"    {phone} -> {msisdn} -> {provider}")

    step(3, "Initiate direct charge")
    body = InitiateChargeBody(
        provider=provider,
        amount=amount,
        phone_number=msisdn,
        currency=env("MULLA_CURRENCY", "RWF"),
        reason=f"Top-up for EV charging session {session_id}",
        application="evstation",
        metadata={"refid": refid, "session_id": session_id, "source": "mulla-sdk/scripts/e2e_topup.py"},
    )
    charge = initiate_charge.sync(client=client, body=body, idempotency_key=refid)
    if charge is None or not charge.id:
        die(f"no charge id in the response: {to_jsonable(charge)} - rerun scripts/initiate_charge.py --raw")
    print(f"    charge id={charge.id}  status={charge.status}")

    step(4, "Remember charge -> session context (EVStation: cache key mulla_charge_<id>)")
    context = {f"mulla_charge_{charge.id}": {"refid": refid, "session_id": session_id, "otp": otp}}
    show("context", context)

    step(5, f"Waiting for the payer to approve on {msisdn} (polling; EVStation uses the webhook)")
    final = wait_for_charge(
        client,
        charge.id,
        interval=env_float("MULLA_POLL_INTERVAL", 5),
        timeout=env_float("MULLA_POLL_TIMEOUT", 180),
        on_poll=lambda c: print(f"    status: {c.status}"),
    )

    step(6, "Map outcome to the top-up record")
    confirmed = get_charge.sync(client=client, charge_id=charge.id) or final
    echoed = confirmed.metadata if isinstance(confirmed.metadata, dict) else {}
    print(f"    metadata echoed back by Mulla: {echoed or '<none>'}")
    if echoed and echoed.get("refid") != refid:
        print("    WARNING: metadata.refid does not match - do not rely on metadata for lookups")

    if confirmed.status is ChargeStatus.SUCCESSFUL:
        print(f"    -> TopUp {refid}: status=successful, success=True, credit {amount} to the tag")
        print("\nRESULT: SUCCESSFUL")
        return 0
    if confirmed.is_terminal:
        print(f"    -> TopUp {refid}: status=failed, success=False ({confirmed.status})")
        print(f"\nRESULT: {confirmed.status}")
        return 2
    print(f"    -> TopUp {refid}: still {confirmed.status} after the timeout; EVStation would wait for the webhook")
    print("\nRESULT: TIMED OUT")
    return 3


if __name__ == "__main__":
    run(main)
