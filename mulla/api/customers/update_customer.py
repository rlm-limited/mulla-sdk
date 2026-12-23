from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.customer import Customer
from ...models.customer_body import CustomerBody
from ...types import Response
from .._base import asend, build_response, path_param, send


def _get_kwargs(*, customer_id: str, body: CustomerBody) -> dict[str, Any]:
    return {"method": "patch", "url": f"/v1/customers/{path_param(customer_id)}", "json": body.to_dict()}


def _parse_response(body: Any) -> Customer:
    return Customer.from_dict(body)


def sync_detailed(*, client: AuthenticatedClient | Client, customer_id: str, body: CustomerBody) -> Response[Customer]:
    """Update Customer. Only the fields set on body are sent."""
    kwargs = _get_kwargs(customer_id=customer_id, body=body)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, customer_id: str, body: CustomerBody) -> Customer | None:
    """Update Customer. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, customer_id=customer_id, body=body).raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, customer_id: str, body: CustomerBody
) -> Response[Customer]:
    """Update Customer"""
    kwargs = _get_kwargs(customer_id=customer_id, body=body)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, customer_id: str, body: CustomerBody) -> Customer | None:
    """Update Customer. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, customer_id=customer_id, body=body)).raise_for_error().parsed
