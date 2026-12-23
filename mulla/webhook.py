"""Handling of the inbound webhook Mulla POSTs to the merchant's registered URL

Everything under ``mulla.api`` is an outbound call to Mulla; this module is the inbound half. A direct
charge returns while still PENDING, and the final outcome arrives later as a POST to the single webhook
URL registered with ``api.webhooks.create_webhook``.

Unlike MTN MoMo's per-request ``X-Callback-Url``, the URL is fixed per merchant, so request-specific
context (a session id, an OTP) cannot ride on the query string. Put your own reference in the charge's
``metadata`` and/or keep a ``charge id -> context`` mapping on your side.

The handler is deliberately framework-agnostic - it takes the raw request body (and headers) and hands
back a status code and a body, leaving the host application to build its own HTTP response::

    from mulla import WebhookHandler, confirm_charge

    def on_event(event):
        charge = confirm_charge(client, event)        # GET /v1/charges/{id} - the source of truth
        if charge.is_successful:
            mark_paid(charge.id)
        elif charge.is_terminal:
            mark_failed(charge.id)

    handler = WebhookHandler(on_event)

FastAPI::

    @app.post("/callback/mulla")
    async def mulla_webhook(request: Request):
        result = await handler.ahandle(await request.body(), request.headers)
        return JSONResponse(result.body, status_code=result.status_code)

Two caveats, both because Mulla does not document its webhook yet:

- **Authenticity.** The signature header and algorithm are unknown. Until they are, confirm every event
  with ``confirm_charge`` instead of trusting the payload; a forged POST then changes nothing. Once the
  scheme is known, pass ``verify=hmac_sha256_verifier(secret, header_name=...)`` (or your own callable).
- **Deduplication.** Assume at-least-once delivery and make the handler idempotent, keyed on the charge id.

Exceptions raised by the registered function propagate untouched, so a failure on the application's side
becomes a 5xx and Mulla can retry. An unparseable body becomes a 400 result; a failed signature check a 401.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import inspect
import json
from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from attrs import define, field

from .client import AuthenticatedClient, Client
from .errors import WebhookParseError
from .models.charge import Charge
from .models.webhook_event import WebhookEvent

WebhookFunc = Callable[[WebhookEvent], None]
AsyncWebhookFunc = Callable[[WebhookEvent], Awaitable[None]]
Verifier = Callable[[bytes, Mapping[str, str]], bool]


def _to_bytes(payload: bytes | str | Mapping[str, Any]) -> bytes:
    if isinstance(payload, bytes):
        return payload
    if isinstance(payload, str):
        return payload.encode("utf-8")
    return json.dumps(payload, separators=(",", ":")).encode("utf-8")


def parse_webhook(payload: bytes | str | Mapping[str, Any]) -> WebhookEvent:
    """Parse a raw Mulla webhook body into a WebhookEvent

    Accepts the raw request body as ``bytes`` (what most web frameworks hand you), as ``str``, or as an
    already-decoded mapping.

    Raises:
        WebhookParseError: If the payload is not valid UTF-8 JSON or is not a JSON object.
    """
    if isinstance(payload, Mapping):
        data: Any = payload
    else:
        if isinstance(payload, bytes):
            try:
                text = payload.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise WebhookParseError(f"Webhook body is not valid UTF-8: {exc}", payload) from exc
        else:
            text = payload

        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise WebhookParseError(f"Webhook body is not valid JSON: {exc}", payload) from exc

    if not isinstance(data, Mapping):
        raise WebhookParseError(
            f"Webhook body must be a JSON object, got {type(data).__name__}",
            payload if isinstance(payload, bytes | str) else None,
        )

    return WebhookEvent.from_dict(data)


def hmac_sha256_verifier(secret: str, header_name: str = "x-mulla-signature") -> Verifier:
    """Build a verifier that checks an HMAC-SHA256 of the raw body against a request header

    Mulla's actual header name and encoding are not documented yet; this accepts the common forms - hex
    or base64 digests, optionally prefixed with ``sha256=``. Confirm the scheme with
    ``scripts/webhook_listener.py`` before relying on it.

    Args:
        secret: The webhook secret (from create/rotate webhook, MULLA_WEBHOOK_SECRET).
        header_name: The header carrying the signature. Matched case-insensitively.
    """
    key = secret.encode("utf-8")
    wanted = header_name.lower()

    def verify(body: bytes, headers: Mapping[str, str]) -> bool:
        signature = next((v for k, v in headers.items() if k.lower() == wanted), None)
        if not signature:
            return False
        signature = signature.strip()
        if signature.lower().startswith("sha256="):
            signature = signature[len("sha256=") :]
        digest = hmac.new(key, body, hashlib.sha256).digest()
        candidates = (digest.hex(), base64.b64encode(digest).decode())
        return any(hmac.compare_digest(signature, candidate) for candidate in candidates)

    return verify


def confirm_charge(client: AuthenticatedClient | Client, event: WebhookEvent | str) -> Charge:
    """Re-fetch the charge a webhook is about, so its status comes from Mulla rather than the payload

    Args:
        client: An AuthenticatedClient.
        event: A parsed WebhookEvent, or a charge id.

    Raises:
        WebhookParseError: If the event carries no charge id.
        errors.MullaAPIError: If the charge cannot be fetched.
    """
    from .api.charges import get_charge

    charge_id = event if isinstance(event, str) else event.charge_id
    if not charge_id:
        raise WebhookParseError("Webhook event carries no charge id to confirm")
    charge = get_charge.sync(client=client, charge_id=charge_id)
    if charge is None:
        raise WebhookParseError(f"Mulla returned an empty body for charge {charge_id}")
    return charge


async def aconfirm_charge(client: AuthenticatedClient | Client, event: WebhookEvent | str) -> Charge:
    """Async version of confirm_charge"""
    from .api.charges import get_charge

    charge_id = event if isinstance(event, str) else event.charge_id
    if not charge_id:
        raise WebhookParseError("Webhook event carries no charge id to confirm")
    charge = await get_charge.asyncio(client=client, charge_id=charge_id)
    if charge is None:
        raise WebhookParseError(f"Mulla returned an empty body for charge {charge_id}")
    return charge


@define
class WebhookResult:
    """The outcome of handling one webhook delivery

    Attributes:
        status_code: 200 accepted, 400 unparseable body, 401 failed signature check.
        body: A small acknowledgement body to return.
        event: The parsed event, or None when it was rejected.
        error: Why it was rejected, or None.
    """

    status_code: int
    body: dict[str, Any]
    event: WebhookEvent | None = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


@define
class WebhookHandler:
    """Dispatches inbound Mulla webhooks to an application-supplied function

    Attributes:
        func: Called with the parsed WebhookEvent. A plain function or a coroutine function (ahandle() only).
        verify: Optional ``(raw_body, headers) -> bool`` check, e.g. hmac_sha256_verifier(...). When it returns
            False the delivery is rejected with 401 and func is not called.
    """

    func: WebhookFunc | AsyncWebhookFunc = field()
    verify: Verifier | None = field(default=None, kw_only=True)

    def _prepare(
        self, payload: bytes | str | Mapping[str, Any], headers: Mapping[str, str] | None
    ) -> WebhookEvent | WebhookResult:
        if self.verify is not None and not self.verify(_to_bytes(payload), dict(headers or {})):
            return _rejected(401, "Webhook signature check failed")
        try:
            return parse_webhook(payload)
        except WebhookParseError as exc:
            return _rejected(400, str(exc))

    def handle(
        self, payload: bytes | str | Mapping[str, Any], headers: Mapping[str, str] | None = None
    ) -> WebhookResult:
        """Verify, parse and dispatch one delivery

        Raises:
            TypeError: If func is a coroutine function; use ahandle() instead.
        """
        if inspect.iscoroutinefunction(self.func):
            raise TypeError(
                f"{getattr(self.func, '__name__', self.func)!r} is a coroutine function; "
                "use 'await handler.ahandle(payload)' instead of 'handler.handle(payload)'"
            )
        prepared = self._prepare(payload, headers)
        if isinstance(prepared, WebhookResult):
            return prepared
        self.func(prepared)
        return _accepted(prepared)

    async def ahandle(
        self, payload: bytes | str | Mapping[str, Any], headers: Mapping[str, str] | None = None
    ) -> WebhookResult:
        """Verify, parse and dispatch one delivery, awaiting func if it is a coroutine function"""
        prepared = self._prepare(payload, headers)
        if isinstance(prepared, WebhookResult):
            return prepared
        result = self.func(prepared)
        if inspect.isawaitable(result):
            await result
        return _accepted(prepared)


def _accepted(event: WebhookEvent) -> WebhookResult:
    return WebhookResult(status_code=200, body={"status": "ok"}, event=event)


def _rejected(status_code: int, message: str) -> WebhookResult:
    return WebhookResult(status_code=status_code, body={"status": "error", "message": message}, error=message)


__all__ = [
    "AsyncWebhookFunc",
    "Verifier",
    "WebhookFunc",
    "WebhookHandler",
    "WebhookResult",
    "aconfirm_charge",
    "confirm_charge",
    "hmac_sha256_verifier",
    "parse_webhook",
]
