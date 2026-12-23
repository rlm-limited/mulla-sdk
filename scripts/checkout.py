"""Create a hosted checkout, and optionally pay it from a phone

uv run python scripts/checkout.py --amount 100
uv run python scripts/checkout.py --amount 100 --pay --phone 0788123456 [--wait]
"""

from _common import base_parser, build_client, die, env, env_float, run, show, show_response, to_jsonable

from mulla import normalize_msisdn, resolve_provider, wait_for_charge
from mulla.api.checkout import get_checkout, initiate_checkout, pay_checkout
from mulla.models import CheckoutBody, PayCheckoutBody


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("--amount", type=float, default=None, help="Default MULLA_TEST_AMOUNT")
    parser.add_argument("--success-url", default="https://example.com/success")
    parser.add_argument("--cancel-url", default="https://example.com/cancel")
    parser.add_argument("--reason", default="Mulla SDK test checkout")
    parser.add_argument("--pay", action="store_true", help="Pay the checkout server-side")
    parser.add_argument("--phone", default=None, help="Payer phone for --pay (default MULLA_TEST_PHONE)")
    parser.add_argument("--provider", default=None, help="auto | MTN_RW | AIRTEL_RW")
    parser.add_argument("--wait", action="store_true", help="With --pay: poll until the charge settles")
    args = parser.parse_args()

    client = build_client()
    amount = args.amount if args.amount is not None else env_float("MULLA_TEST_AMOUNT", 100)
    amount = int(amount) if float(amount).is_integer() else amount

    body = CheckoutBody(
        amount=amount,
        success_url=args.success_url,
        cancel_url=args.cancel_url,
        currency=env("MULLA_CURRENCY", "RWF"),
        reason=args.reason,
        metadata={"source": "mulla-sdk/scripts/checkout.py"},
    )
    response = initiate_checkout.sync_detailed(client=client, body=body)
    show_response("POST /v1/charges/checkout", response, raw=args.raw)
    if response.parsed is None:
        return 1
    checkout = response.parsed
    show("checkout", to_jsonable(checkout))
    print(f"\nid: {checkout.id}\ntoken: {checkout.token}\nurl: {checkout.url}")

    if not checkout.id or not checkout.token:
        print("Could not find id/token in the response - rerun with --raw and update models/checkout.py.")
        return 1

    fetched = get_checkout.sync_detailed(client=client, charge_id=checkout.id, token=checkout.token)
    show_response(f"GET /v1/checkout/{checkout.id}", fetched, raw=args.raw)

    if not args.pay:
        return 0

    phone = args.phone or env("MULLA_TEST_PHONE")
    if not phone:
        die("--pay needs --phone or MULLA_TEST_PHONE")
    phone_number = normalize_msisdn(phone)
    provider = resolve_provider(phone_number, args.provider or env("MULLA_TEST_PROVIDER", "auto"))
    paid = pay_checkout.sync_detailed(
        client=client,
        charge_id=checkout.id,
        token=checkout.token,
        body=PayCheckoutBody(provider=provider, phone_number=phone_number),
    )
    show_response(f"POST /v1/checkout/{checkout.id}/pay", paid, raw=args.raw)
    if paid.parsed is None:
        return 1
    show("charge", to_jsonable(paid.parsed))

    if args.wait:
        charge_id = paid.parsed.id or checkout.id
        final = wait_for_charge(
            client,
            charge_id,
            interval=env_float("MULLA_POLL_INTERVAL", 5),
            timeout=env_float("MULLA_POLL_TIMEOUT", 180),
            on_poll=lambda c: print(f"  status: {c.status}"),
        )
        print(f"\nRESULT: {final.status}")
        return 0 if final.is_successful else 2
    return 0


if __name__ == "__main__":
    run(main)
