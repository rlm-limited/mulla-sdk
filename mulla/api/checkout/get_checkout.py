from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.checkout import Checkout
from ...types import Response
from .._base import asend, build_response, path_param, send


def _get_kwargs(*, charge_id: str, token: str) -> dict[str, Any]:
    return {"method": "get", "url": f"/v1/checkout/{path_param(charge_id)}", "params": {"token": token}}


def _parse_response(body: Any) -> Checkout:
    return Checkout.from_dict(body)


def sync_detailed(*, client: AuthenticatedClient | Client, charge_id: str, token: str) -> Response[Checkout]:
    """Get Checkout

    Args:
        charge_id (str): Checkout.id from initiate_checkout.
        token (str): Checkout.token from initiate_checkout.

    Returns:
        Response[Checkout]
    """
    kwargs = _get_kwargs(charge_id=charge_id, token=token)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(*, client: AuthenticatedClient | Client, charge_id: str, token: str) -> Checkout | None:
    """Get Checkout. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, charge_id=charge_id, token=token).raise_for_error().parsed


async def asyncio_detailed(*, client: AuthenticatedClient | Client, charge_id: str, token: str) -> Response[Checkout]:
    """Get Checkout. See sync_detailed."""
    kwargs = _get_kwargs(charge_id=charge_id, token=token)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(*, client: AuthenticatedClient | Client, charge_id: str, token: str) -> Checkout | None:
    """Get Checkout. Raises errors.MullaAPIError on a non-2xx answer."""
    return (await asyncio_detailed(client=client, charge_id=charge_id, token=token)).raise_for_error().parsed
