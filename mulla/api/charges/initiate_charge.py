from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.charge import Charge
from ...models.initiate_charge_body import InitiateChargeBody
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, idempotency_key, send


def _get_kwargs(*, body: InitiateChargeBody, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    return {
        "method": "post",
        "url": "/v1/charges/initiate",
        "json": body.to_dict(),
        "headers": {
            "Content-Type": "application/json",
            "x-idempotency-key": idempotency_key(idempotency_key_),
        },
    }


def _parse_response(body: Any) -> Charge:
    return Charge.from_dict(body)


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: InitiateChargeBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[Charge]:
    """Initiate Direct Charge

     Sends a payment prompt (USSD push) to the payer's MTN or Airtel wallet. The call returns while the
    charge is still PENDING; the final status arrives on the merchant webhook, or can be polled with
    get_charge.

    Args:
        body (InitiateChargeBody):
        idempotency_key (str | Unset): Sent as x-idempotency-key. Pass your own reference (e.g. a top-up id) so a
            retried call cannot charge twice. A random UUID4 is used when omitted.

    Raises:
        errors.UnexpectedStatus: On a non-2xx answer if Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Charge]: parsed on 2xx, error set otherwise.
    """
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: InitiateChargeBody,
    idempotency_key: str | Unset = UNSET,
) -> Charge | None:
    """Initiate Direct Charge. See sync_detailed.

    Raises:
        errors.MullaAPIError: If Mulla answers with a non-2xx status.
    """
    return sync_detailed(client=client, body=body, idempotency_key=idempotency_key).raise_for_error().parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: InitiateChargeBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[Charge]:
    """Initiate Direct Charge. See sync_detailed."""
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: InitiateChargeBody,
    idempotency_key: str | Unset = UNSET,
) -> Charge | None:
    """Initiate Direct Charge. See sync_detailed.

    Raises:
        errors.MullaAPIError: If Mulla answers with a non-2xx status.
    """
    response = await asyncio_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
