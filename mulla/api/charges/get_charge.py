from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.charge import Charge
from ...types import Response
from .._base import asend, build_response, path_param, send


def _get_kwargs(*, charge_id: str) -> dict[str, Any]:
    return {"method": "get", "url": f"/v1/charges/{path_param(charge_id)}"}


def _parse_response(body: Any) -> Charge:
    return Charge.from_dict(body)


def sync_detailed(*, client: AuthenticatedClient | Client, charge_id: str) -> Response[Charge]:
    """Get Charge

     Fetches one charge. Use it to poll a PENDING charge, or to confirm a webhook delivery.

    Args:
        charge_id (str): The id returned by initiate_charge.

    Returns:
        Response[Charge]
    """
    return build_response(
        client=client, response=send(client, _get_kwargs(charge_id=charge_id)), parser=_parse_response
    )


def sync(*, client: AuthenticatedClient | Client, charge_id: str) -> Charge | None:
    """Get Charge. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, charge_id=charge_id).raise_for_error().parsed


async def asyncio_detailed(*, client: AuthenticatedClient | Client, charge_id: str) -> Response[Charge]:
    """Get Charge. See sync_detailed."""
    response = await asend(client, _get_kwargs(charge_id=charge_id))
    return build_response(client=client, response=response, parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, charge_id: str) -> Charge | None:
    """Get Charge. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, charge_id=charge_id)).raise_for_error().parsed
