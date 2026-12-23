from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar
from urllib.parse import parse_qs, urlparse

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, parse_enum, pop_first, unwrap_data
from .charge_status import ChargeStatus

T = TypeVar("T", bound="Checkout")


@define
class Checkout(AdditionalPropertiesMixin):
    """A hosted checkout session, as returned by ``initiate_checkout`` and ``get_checkout``

    Attributes:
        id (str | Unset): The charge id behind the checkout.
        token (str | Unset): The checkout session token, needed by ``get_checkout`` and ``pay_checkout``.
            Taken from the response, or from the ``token`` query parameter of ``url`` if only that is returned.
        url (str | Unset): The hosted checkout page to send the payer to.
        status (ChargeStatus | str | Unset):
        amount (int | float | str | Unset):
        currency (str | Unset):
    """

    id: str | Unset = UNSET
    token: str | Unset = UNSET
    url: str | Unset = UNSET
    status: ChargeStatus | str | Unset = UNSET
    amount: int | float | str | Unset = UNSET
    currency: str | Unset = UNSET
    raw: dict[str, Any] = field(factory=dict, kw_only=True, repr=False)
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        data = unwrap_data(src_dict)
        d = dict(data)
        raw = dict(data)
        checkout_id = pop_first(d, "id", "_id", "charge_id")
        token = pop_first(d, "token", "checkout_token", "session_token")
        url = pop_first(d, "url", "checkout_url", "payment_url", "link")
        if token in (UNSET, None) and isinstance(url, str):
            token = parse_qs(urlparse(url).query).get("token", [UNSET])[0]
        return cls(
            id=str(checkout_id) if checkout_id not in (UNSET, None) else UNSET,
            token=token,
            url=url,
            status=parse_enum(ChargeStatus, d.pop("status", UNSET)),
            amount=d.pop("amount", UNSET),
            currency=d.pop("currency", UNSET),
            raw=raw,
            additional_properties=d,
        )
