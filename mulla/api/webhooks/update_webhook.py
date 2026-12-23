from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.webhook_config import WebhookConfig
from ...models.webhook_config_body import WebhookConfigBody
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, send


def _get_kwargs(*, body: WebhookConfigBody, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"method": "patch", "url": "/v1/webhooks"}
    kwargs["json"] = body.to_dict()

    return kwargs


def _parse_response(body: Any) -> WebhookConfig:
    return WebhookConfig.from_dict(body)


def sync_detailed(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Update Webhook

     Changes the webhook URL or turns delivery on/off. idempotency_key is ignored.

    Returns:
        Response[WebhookConfig]
    """
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> WebhookConfig | None:
    """Update Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = sync_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> Response[WebhookConfig]:
    """Update Webhook. See sync_detailed."""
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *, client: AuthenticatedClient | Client, body: WebhookConfigBody, idempotency_key: str | Unset = UNSET
) -> WebhookConfig | None:
    """Update Webhook. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
