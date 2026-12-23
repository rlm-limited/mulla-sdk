from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.webhook_config import WebhookConfig
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, send


def _get_kwargs(*, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"method": "get", "url": "/v1/webhooks"}

    return kwargs


def _parse_response(body: Any) -> WebhookConfig:
    return WebhookConfig.from_dict(body)


def sync_detailed(
    *, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Get Webhook

     Returns the merchant's webhook configuration. idempotency_key is ignored.

    Returns:
        Response[WebhookConfig]
    """
    kwargs = _get_kwargs(idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET) -> WebhookConfig | None:
    """Get Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = sync_detailed(client=client, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Get Webhook. See sync_detailed."""
    kwargs = _get_kwargs(idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *, client: AuthenticatedClient | Client, idempotency_key: str | Unset = UNSET
) -> WebhookConfig | None:
    """Get Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(client=client, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
