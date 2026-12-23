from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, build_body

T = TypeVar("T", bound="ShippingDetails")


@define
class ShippingDetails(AdditionalPropertiesMixin):
    """Where the goods go. The collection only shows ``city``; extra keys go in additional_properties.

    Attributes:
        name (str | Unset): Recipient name.
        address (str | Unset): Street address.
        city (str | Unset): City. Example: Kigali.
        country (str | Unset): Country.
    """

    name: str | Unset = UNSET
    address: str | Unset = UNSET
    city: str | Unset = UNSET
    country: str | Unset = UNSET
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return build_body(
            self.additional_properties,
            {"name": self.name, "address": self.address, "city": self.city, "country": self.country},
        )

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        return cls(
            name=d.pop("name", UNSET),
            address=d.pop("address", UNSET),
            city=d.pop("city", UNSET),
            country=d.pop("country", UNSET),
            additional_properties=d,
        )
