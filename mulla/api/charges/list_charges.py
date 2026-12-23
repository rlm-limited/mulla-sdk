from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.charge import Charge
from ...models.charge_status import ChargeStatus
from ...models.page import Page
from ...models.sort_direction import SortDirection
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, query, send


def _get_kwargs(**params: Any) -> dict[str, Any]:
    return {"method": "get", "url": "/v1/charges", "params": query(**params)}


def _parse_response(body: Any) -> Page[Charge]:
    return Page.from_payload(body, Charge.from_dict)


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    status: ChargeStatus | str | Unset = UNSET,
    keyword: str | Unset = UNSET,
    sort_field: str | Unset = UNSET,
    sort_direction: SortDirection | str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    end_date: str | Unset = UNSET,
    page: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[Page[Charge]]:
    """List Charges

    Args:
        status (ChargeStatus | str | Unset): PENDING | SUCCESSFUL | FAILED | EXPIRED.
        keyword (str | Unset): Search text.
        sort_field (str | Unset): Column to sort by, e.g. created_at.
        sort_direction (SortDirection | str | Unset): ASC | DESC.
        start_date (str | Unset): Inclusive, YYYY-MM-DD.
        end_date (str | Unset): Inclusive, YYYY-MM-DD.
        page (int | Unset): Default 1.
        limit (int | Unset): Default 20.

    Returns:
        Response[Page[Charge]]
    """
    kwargs = _get_kwargs(
        status=status,
        keyword=keyword,
        sortField=sort_field,
        sortDirection=sort_direction,
        start_date=start_date,
        end_date=end_date,
        page=page,
        limit=limit,
    )
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, **filters: Any) -> Page[Charge] | None:
    """List Charges. Takes the same filters as sync_detailed. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, **filters).raise_for_error().parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    status: ChargeStatus | str | Unset = UNSET,
    keyword: str | Unset = UNSET,
    sort_field: str | Unset = UNSET,
    sort_direction: SortDirection | str | Unset = UNSET,
    start_date: str | Unset = UNSET,
    end_date: str | Unset = UNSET,
    page: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[Page[Charge]]:
    """List Charges. See sync_detailed."""
    kwargs = _get_kwargs(
        status=status,
        keyword=keyword,
        sortField=sort_field,
        sortDirection=sort_direction,
        start_date=start_date,
        end_date=end_date,
        page=page,
        limit=limit,
    )
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, **filters: Any) -> Page[Charge] | None:
    """List Charges. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, **filters)).raise_for_error().parsed
