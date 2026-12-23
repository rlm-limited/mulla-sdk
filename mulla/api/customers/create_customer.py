from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.customer import Customer
from ...models.customer_body import CustomerBody
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, idempotency_key, send


def _get_kwargs(*, body: CustomerBody, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    return {
        "method": "post",
        "url": "/v1/customers",
        "json": body.to_dict(),
        "headers": {"Content-Type": "application/json", "x-idempotency-key": idempotency_key(idempotency_key_)},
    }


def _parse_response(body: Any) -> Customer:
    return Customer.from_dict(body)


def sync_detailed(
    *, client: AuthenticatedClient | Client, body: CustomerBody, idempotency_key: str | Unset = UNSET
) -> Response[Customer]:
    """Create Customer

    Returns:
        Response[Customer]
    """
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(
    *, client: AuthenticatedClient | Client, body: CustomerBody, idempotency_key: str | Unset = UNSET
) -> Customer | None:
    """Create Customer. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, body=body, idempotency_key=idempotency_key).raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, body: CustomerBody, idempotency_key: str | Unset = UNSET
) -> Response[Customer]:
    """Create Customer. See sync_detailed."""
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *, client: AuthenticatedClient | Client, body: CustomerBody, idempotency_key: str | Unset = UNSET
) -> Customer | None:
    """Create Customer. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
