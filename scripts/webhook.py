"""Manage the merchant webhook (one URL per merchant)

    uv run python scripts/webhook.py get
    uv run python scripts/webhook.py create --url https://<public-host>/callback/mulla
    uv run python scripts/webhook.py update [--url ...] [--active true|false]
    uv run python scripts/webhook.py test
    uv run python scripts/webhook.py rotate

--url defaults to MULLA_WEBHOOK_URL. A secret returned by create/rotate is printed once: put it in
MULLA_WEBHOOK_SECRET.
"""

from _common import base_parser, build_client, die, env, mask, run, show, show_response, to_jsonable

from mulla.api.webhooks import create_webhook, get_webhook, rotate_webhook_secret, test_webhook, update_webhook
from mulla.models import WebhookConfigBody
from mulla.types import UNSET


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("action", choices=["get", "create", "update", "test", "rotate"])
    parser.add_argument("--url", default=None, help="Default MULLA_WEBHOOK_URL")
    parser.add_argument("--active", choices=["true", "false"], default=None)
    args = parser.parse_args()

    client = build_client()
    url = args.url or env("MULLA_WEBHOOK_URL")
    active = UNSET if args.active is None else args.active == "true"

    if args.action == "get":
        response = get_webhook.sync_detailed(client=client)
    elif args.action == "create":
        if not url:
            die("create needs --url or MULLA_WEBHOOK_URL")
        body = WebhookConfigBody(url=url, is_active=True if active is UNSET else active)
        response = create_webhook.sync_detailed(client=client, body=body)
    elif args.action == "update":
        body = WebhookConfigBody(url=args.url or UNSET, is_active=active)
        if not body.to_dict():
            die("update needs --url and/or --active")
        response = update_webhook.sync_detailed(client=client, body=body)
    elif args.action == "test":
        response = test_webhook.sync_detailed(client=client)
    else:
        response = rotate_webhook_secret.sync_detailed(client=client)

    show_response(f"webhook {args.action}", response, raw=args.raw)
    if response.parsed is None:
        return 0 if response.ok else 1

    config = response.parsed
    data = to_jsonable(config)
    if config.secret:
        print(f"\nWebhook secret (shown once - store it in MULLA_WEBHOOK_SECRET): {config.secret}")
        data = {**data, **{k: mask(str(v)) for k, v in data.items() if "secret" in k.lower()}}
    show("webhook", data)
    if args.action == "test":
        print("\nIf scripts/webhook_listener.py is running behind your tunnel, the test event should appear there.")
    return 0


if __name__ == "__main__":
    run(main)
