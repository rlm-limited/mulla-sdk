"""A local webhook receiver for discovering Mulla's real webhook payload and signature header

    uv run python scripts/webhook_listener.py [--port 8787] [--no-confirm] [--no-save]

Expose it with a tunnel and register the tunnel URL, then trigger a test event:

    cloudflared tunnel --url http://localhost:8787        # or: ngrok http 8787
    uv run python scripts/webhook.py create --url https://<tunnel-host>/callback/mulla
    uv run python scripts/webhook.py test

For every POST it prints all headers and the raw body, parses it with mulla.parse_webhook, re-fetches the
charge from Mulla (confirm_charge) when a charge id is present, checks the HMAC-SHA256 signature against
MULLA_WEBHOOK_SECRET under every header that looks like a signature, and answers 200. Captures are saved
under captures/ (git-ignored) so they can be turned into test fixtures.
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from _common import REPO_ROOT, base_parser, build_client, env, mask, run

from mulla import MullaAPIError, WebhookParseError, confirm_charge, hmac_sha256_verifier, parse_webhook

SIGNATURE_HINTS = ("signature", "sign", "hmac", "x-mulla")


def make_handler(client, confirm: bool, save_dir: Path | None, secret: str | None):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # quieter default logging
            pass

        def _reply(self, status: int, body: dict):
            payload = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            self._reply(200, {"status": "listening"})

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length)
            headers = {k: v for k, v in self.headers.items()}
            stamp = time.strftime("%Y%m%d-%H%M%S")

            print("\n" + "=" * 72)
            print(f"{stamp}  POST {self.path}  from {self.client_address[0]}")
            print("-- headers")
            for k, v in headers.items():
                print(f"  {k}: {v}")
            print("-- body")
            try:
                print(json.dumps(json.loads(raw), indent=2, ensure_ascii=False))
            except ValueError:
                print(raw.decode(errors="replace") or "<empty>")

            report: dict = {"path": self.path, "headers": headers, "body": raw.decode(errors="replace")}

            sig_headers = [k for k in headers if any(h in k.lower() for h in SIGNATURE_HINTS)]
            if sig_headers:
                print(f"-- signature-like headers: {', '.join(sig_headers)}")
                if secret:
                    for name in sig_headers:
                        ok = hmac_sha256_verifier(secret, header_name=name)(raw, headers)
                        print(f"   HMAC-SHA256(body, MULLA_WEBHOOK_SECRET) matches {name}: {ok}")
                        report.setdefault("signature_checks", {})[name] = ok
                else:
                    print("   set MULLA_WEBHOOK_SECRET to test them as HMAC-SHA256 signatures")
            else:
                print("-- no signature-like header found")

            try:
                event = parse_webhook(raw)
            except WebhookParseError as exc:
                print(f"-- parse_webhook: REJECTED ({exc})")
                self._reply(400, {"status": "error", "message": str(exc)})
                return

            print(f"-- parsed: event={event.event!s} charge_id={event.charge_id} status={event.status!s}")
            report["parsed"] = {"event": str(event.event), "charge_id": event.charge_id, "status": str(event.status)}

            if confirm and event.charge_id:
                try:
                    charge = confirm_charge(client, event)
                    print(f"-- confirm_charge: status from GET /v1/charges/{charge.id} = {charge.status}")
                    report["confirmed"] = charge.to_dict()
                except (MullaAPIError, WebhookParseError) as exc:
                    print(f"-- confirm_charge failed: {exc}")
                    report["confirmed_error"] = str(exc)

            if save_dir is not None:
                save_dir.mkdir(parents=True, exist_ok=True)
                path = save_dir / f"webhook-{stamp}-{time.time_ns() % 1_000_000}.json"
                path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
                print(f"-- saved {path.relative_to(REPO_ROOT) if path.is_relative_to(REPO_ROOT) else path}")

            self._reply(200, {"status": "ok"})

    return Handler


def main() -> int:
    parser = base_parser(__doc__)
    parser.add_argument("--port", type=int, default=int(env("MULLA_LISTENER_PORT", "8787")))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--no-confirm", action="store_true", help="Do not re-fetch the charge from Mulla")
    parser.add_argument("--no-save", action="store_true", help="Do not write captures/ files")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # show deliveries immediately even when piped to a file

    client = build_client()
    secret = env("MULLA_WEBHOOK_SECRET")
    save_dir = None if args.no_save else REPO_ROOT / "captures"

    server = ThreadingHTTPServer((args.host, args.port), make_handler(client, not args.no_confirm, save_dir, secret))
    print(f"Listening on http://{args.host}:{args.port}  (any path)  webhook secret: {mask(secret)}")
    print("Ctrl+C to stop.")
    try:
        server.serve_forever()
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    run(main)
