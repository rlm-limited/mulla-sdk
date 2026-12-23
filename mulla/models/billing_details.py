from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, build_body

T = TypeVar("T", bound="BillingDetails")


@define
class BillingDetails(AdditionalPropertiesMixin):
    """Who is paying. The collection only shows ``name``; extra keys go in additional_properties.

    Attributes:
        name (str | Unset): Payer name. Example: Jean Uwimana.
        email (str | Unset): Payer email.
        phone (str | Unset): Payer phone.
        address (str | Unset): Payer address.
    """

    name: str | Unset = UNSET
    email: str | Unset = UNSET
    phone: str | Unset = UNSET
    address: str | Unset = UNSET
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return build_body(
            self.additional_properties,
            {"name": self.name, "email": self.email, "phone": self.phone, "address": self.address},
        )

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        return cls(
            name=d.pop("name", UNSET),
            email=d.pop("email", UNSET),
            phone=d.pop("phone", UNSET),
            address=d.pop("address", UNSET),
            additional_properties=d,
        )
