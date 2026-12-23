from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.charge import Charge
from ...models.pay_checkout_body import PayCheckoutBody
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, idempotency_key, path_param, send


def _get_kwargs(
    *, charge_id: str, token: str, body: PayCheckoutBody, idempotency_key_: str | Unset = UNSET
) -> dict[str, Any]:
    return {
        "method": "post",
        "url": f"/v1/checkout/{path_param(charge_id)}/pay",
        "params": {"token": token},
        "json": body.to_dict(),
        "headers": {"Content-Type": "application/json", "x-idempotency-key": idempotency_key(idempotency_key_)},
    }


def _parse_response(body: Any) -> Charge:
    return Charge.from_dict(body)


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    charge_id: str,
    token: str,
    body: PayCheckoutBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[Charge]:
    """Pay Checkout

     Pays a checkout session from a mobile wallet, which sends the payer a USSD push.

    Args:
        charge_id (str): Checkout.id.
        token (str): Checkout.token.
        body (PayCheckoutBody):
        idempotency_key (str | Unset): Sent as x-idempotency-key; a random UUID4 when omitted.

    Returns:
        Response[Charge]
    """
    kwargs = _get_kwargs(charge_id=charge_id, token=token, body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    charge_id: str,
    token: str,
    body: PayCheckoutBody,
    idempotency_key: str | Unset = UNSET,
) -> Charge | None:
    """Pay Checkout. Raises errors.MullaAPIError on a non-2xx answer."""
    response = sync_detailed(
        client=client, charge_id=charge_id, token=token, body=body, idempotency_key=idempotency_key
    )
    return response.raise_for_error().parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    charge_id: str,
    token: str,
    body: PayCheckoutBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[Charge]:
    """Pay Checkout. See sync_detailed."""
    kwargs = _get_kwargs(charge_id=charge_id, token=token, body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    charge_id: str,
    token: str,
    body: PayCheckoutBody,
    idempotency_key: str | Unset = UNSET,
) -> Charge | None:
    """Pay Checkout. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(
        client=client, charge_id=charge_id, token=token, body=body, idempotency_key=idempotency_key
    )
    return response.raise_for_error().parsed
