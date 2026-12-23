from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.customer import Customer
from ...types import Response
from .._base import asend, build_response, path_param, send


def _get_kwargs(*, customer_id: str) -> dict[str, Any]:
    return {"method": "get", "url": f"/v1/customers/{path_param(customer_id)}"}


def _parse_response(body: Any) -> Customer:
    return Customer.from_dict(body)


def sync_detailed(*, client: AuthenticatedClient | Client, customer_id: str) -> Response[Customer]:
    """Get Customer Details"""
    kwargs = _get_kwargs(customer_id=customer_id)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, customer_id: str) -> Customer | None:
    """Get Customer Details. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, customer_id=customer_id).raise_for_error().parsed


async def asyncio_detailed(*, client: AuthenticatedClient | Client, customer_id: str) -> Response[Customer]:
    """Get Customer Details"""
    kwargs = _get_kwargs(customer_id=customer_id)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, customer_id: str) -> Customer | None:
    """Get Customer Details. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, customer_id=customer_id)).raise_for_error().parsed
