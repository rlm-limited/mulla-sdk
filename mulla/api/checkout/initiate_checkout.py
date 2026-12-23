from typing import Any

from ...client import AuthenticatedClient, Client
from ...models.checkout import Checkout
from ...models.checkout_body import CheckoutBody
from ...types import UNSET, Response, Unset
from .._base import asend, build_response, idempotency_key, send


def _get_kwargs(*, body: CheckoutBody, idempotency_key_: str | Unset = UNSET) -> dict[str, Any]:
    return {
        "method": "post",
        "url": "/v1/charges/checkout",
        "json": body.to_dict(),
        "headers": {"Content-Type": "application/json", "x-idempotency-key": idempotency_key(idempotency_key_)},
    }


def _parse_response(body: Any) -> Checkout:
    return Checkout.from_dict(body)


def sync_detailed(
    *, client: AuthenticatedClient | Client, body: CheckoutBody, idempotency_key: str | Unset = UNSET
) -> Response[Checkout]:
    """Initiate A Checkout

     Creates a hosted checkout session. Send the payer to Checkout.url, or pay it server-side with
    pay_checkout using Checkout.id and Checkout.token.

    Args:
        body (CheckoutBody):
        idempotency_key (str | Unset): Sent as x-idempotency-key; a random UUID4 when omitted.

    Returns:
        Response[Checkout]
    """
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=send(client, kwargs), parser=_parse_response)


def sync(
    *, client: AuthenticatedClient | Client, body: CheckoutBody, idempotency_key: str | Unset = UNSET
) -> Checkout | None:
    """Initiate A Checkout. Raises errors.MullaAPIError on a non-2xx answer."""
    return sync_detailed(client=client, body=body, idempotency_key=idempotency_key).raise_for_error().parsed


async def asyncio_detailed(
    *, client: AuthenticatedClient | Client, body: CheckoutBody, idempotency_key: str | Unset = UNSET
) -> Response[Checkout]:
    """Initiate A Checkout. See sync_detailed."""
    kwargs = _get_kwargs(body=body, idempotency_key_=idempotency_key)
    return build_response(client=client, response=await asend(client, kwargs), parser=_parse_response)


async def asyncio(
    *, client: AuthenticatedClient | Client, body: CheckoutBody, idempotency_key: str | Unset = UNSET
) -> Checkout | None:
    """Initiate A Checkout. Raises errors.MullaAPIError on a non-2xx answer."""
    response = await asyncio_detailed(client=client, body=body, idempotency_key=idempotency_key)
    return response.raise_for_error().parsed
