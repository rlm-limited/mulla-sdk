"""List recent charges

uv run python scripts/list_charges.py [--status PENDING] [--limit 5] [--raw]
"""

from _common import base_parser, build_client, run, show, show_response

from mulla.api.charges import list_charges
from mulla.types import UNSET


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("--status", choices=["PENDING", "SUCCESSFUL", "FAILED", "EXPIRED"])
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--keyword")
    args = parser.parse_args()

    client = build_client()
    filters = {"limit": args.limit, "page": args.page, "sort_field": "created_at", "sort_direction": "DESC"}
    if args.status:
        filters["status"] = args.status
    if args.keyword:
        filters["keyword"] = args.keyword

    response = list_charges.sync_detailed(client=client, **filters)
    show_response("GET /v1/charges", response, raw=args.raw)
    if response.parsed is None:
        return 1

    page = response.parsed
    print(f"\n{len(page)} charge(s)")
    for c in page:
        cols = (c.id, c.status, c.amount, c.currency, c.provider, c.phone_number, c.created_at)
        print("  " + "  ".join("-" if v is UNSET or v is None else str(v) for v in cols))
    if page.meta:
        show("pagination / meta", page.meta)
    return 0


if __name__ == "__main__":
    run(main)
