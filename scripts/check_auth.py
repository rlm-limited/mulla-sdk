"""Check that MULLA_BASE_URL and the credential (MULLA_API_SECRET, or MULLA_ACCESS_TOKEN) work

Calls two read-only endpoints and reports what Mulla answered. Nothing is charged.

    uv run python scripts/check_auth.py [--raw]
"""

from _common import base_parser, build_client, print_config, run, show, show_response

from mulla.api.charges import list_charges
from mulla.api.misc import list_currencies


def main() -> int:
    args = base_parser(__doc__).parse_args()
    client = build_client()
    print("Mulla configuration:")
    print_config(client)

    currencies = list_currencies.sync_detailed(client=client, limit=50)
    show_response("GET /v1/currencies", currencies, raw=args.raw)
    if currencies.parsed is not None:
        show("currencies", [c.get("code", c) for c in currencies.parsed.items])

    charges = list_charges.sync_detailed(client=client, limit=1)
    show_response("GET /v1/charges?limit=1", charges, raw=args.raw)
    if charges.parsed is not None:
        show("latest charge", [c.to_dict() for c in charges.parsed.items])

    if currencies.ok and charges.ok:
        print("\nOK: credentials accepted.")
        return 0
    print(
        "\nFAILED: see the errors above. 401/403: wrong API key or token. "
        "404 (HTML from nginx): wrong base URL - it must end in /gateway."
    )
    return 1


if __name__ == "__main__":
    run(main)
