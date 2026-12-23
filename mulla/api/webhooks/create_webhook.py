from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.webhook_config import WebhookConfig
from ...models.webhook_config_body import WebhookConfigBody
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, idempotency_key, send


def _get_kwargs(*, body: WebhookConfigBody, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"method": "post", "url": "/v1/webhooks"}
    kwargs["json"] = body.to_dict()
    kwargs["headers"] = {"Content-Type": "application/json", "x-idempotency-key": idempotency_key(idempotency_key_)}
    return kwargs


def _parse_response(body: Any) -> WebhookConfig:
    return WebhookConfig.from_dict(body)


def sync_detailed(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Create Webhook

     Registers the URL Mulla posts payment events to. There is one webhook per merchant.

    Returns:
        Response[WebhookConfig]
    """
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> WebhookConfig | None:
    """Create Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = sync_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Create Webhook. See sync_detailed."""
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> WebhookConfig | None:
    """Create Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
