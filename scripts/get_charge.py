"""Fetch one charge

uv run python scripts/get_charge.py <charge_id> [--raw]
"""

from _common import base_parser, build_client, run, show, show_response, to_jsonable

from mulla.api.charges import get_charge


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("charge_id")
    args = parser.parse_args()

    client = build_client()
    response = get_charge.sync_detailed(client=client, charge_id=args.charge_id)
    show_response(f"GET /v1/charges/{args.charge_id}", response, raw=args.raw)
    if response.parsed is None:
        return 1
    show("charge", to_jsonable(response.parsed))
    print(f"\nstatus: {response.parsed.status}  terminal: {response.parsed.is_terminal}")
    return 0


if __name__ == "__main__":
    run(main)
