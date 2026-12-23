from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.webhook_config import WebhookConfig
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, idempotency_key, send


def _get_kwargs(*, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"method": "post", "url": "/v1/webhooks/test"}

    kwargs["headers"] = {"Content-Type": "application/json", "x-idempotency-key": idempotency_key(idempotency_key_)}
    return kwargs


def _parse_response(body: Any) -> WebhookConfig:
    return WebhookConfig.from_dict(body)


def sync_detailed(
    *, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Test Webhook

     Asks Mulla to send a test event to the registered URL. Pair with scripts/webhook_listener.py to see the real payload.

    Returns:
        Response[WebhookConfig]
    """
    kwargs = _get_kwargs(idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET) -> WebhookConfig | None:
    """Test Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = sync_detailed(client=client, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Test Webhook. See sync_detailed."""
    kwargs = _get_kwargs(idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET
) -> WebhookConfig | None:
    """Test Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(client=client, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
