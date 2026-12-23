from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.page import Page
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, query, send


def _get_kwargs(**params: Any) -> dict[str, Any]:
    return {"method": "get", "url": "/v1/countries", "params": query(**params)}


def _parse_response(body: Any) -> Page[dict[str, Any]]:
    return Page.from_payload(body, dict)


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    keyword: str | Unset = UNSET,
    iso: str | Unset = UNSET,
    currency: str | Unset = UNSET,
    is_supported: bool | Unset = UNSET,
    page: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[Page[dict[str, Any]]]:
    """List Countries

    Args:
        keyword (str | Unset): Free-text search.
        iso (str | Unset): ISO country code, e.g. RW.
        currency (str | Unset): Currency code filter.
        is_supported (bool | Unset): Only supported countries when True.
        page (int | Unset): Default 1.
        limit (int | Unset): Default 20.

    Returns:
        Response[Page[dict[str, Any]]]
    """
    kwargs = _get_kwargs(keyword=keyword, iso=iso, currency=currency, is_supported=is_supported, page=page, limit=limit)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, **filters: Any) -> Page[dict[str, Any]] | None:
    """List Countries. Takes the same filters as sync_detailed. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, **filters).raise_for_error().parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    keyword: str | Unset = UNSET,
    iso: str | Unset = UNSET,
    currency: str | Unset = UNSET,
    is_supported: bool | Unset = UNSET,
    page: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[Page[dict[str, Any]]]:
    """List Countries. See sync_detailed."""
    kwargs = _get_kwargs(keyword=keyword, iso=iso, currency=currency, is_supported=is_supported, page=page, limit=limit)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, **filters: Any) -> Page[dict[str, Any]] | None:
    """List Countries. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, **filters)).raise_for_error().parsed
