from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.customer import Customer
from ...models.page import Page
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, query, send


def _get_kwargs(**params: Any) -> dict[str, Any]:
    return {"method": "get", "url": "/v1/customers", "params": query(**params)}


def _parse_response(body: Any) -> Page[Customer]:
    return Page.from_payload(body, Customer.from_dict)


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    keyword: str | Unset = UNSET,
    sort_field: str | Unset = UNSET,
    sort_direction: str | Unset = UNSET,
    page: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[Page[Customer]]:
    """Get Customers

    Args:
        keyword (str | Unset): Free-text search.
        sort_field (str | Unset): Column to sort by, e.g. name.
        sort_direction (str | Unset): ASC | DESC.
        page (int | Unset): Default 1.
        limit (int | Unset): Default 20.

    Returns:
        Response[Page[Customer]]
    """
    kwargs = _get_kwargs(keyword=keyword, sortField=sort_field, sortDirection=sort_direction, page=page, limit=limit)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, **filters: Any) -> Page[Customer] | None:
    """Get Customers. Takes the same filters as sync_detailed. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, **filters).raise_for_error().parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    keyword: str | Unset = UNSET,
    sort_field: str | Unset = UNSET,
    sort_direction: str | Unset = UNSET,
    page: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[Page[Customer]]:
    """Get Customers. See sync_detailed."""
    kwargs = _get_kwargs(keyword=keyword, sortField=sort_field, sortDirection=sort_direction, page=page, limit=limit)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, **filters: Any) -> Page[Customer] | None:
    """Get Customers. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, **filters)).raise_for_error().parsed
