from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, pop_first, unwrap_data

T = TypeVar("T", bound="Customer")


@define
class Customer(AdditionalPropertiesMixin):
    """A merchant customer

    Attributes:
        id (str | Unset): Use it in CustomerRef when creating charges.
        full_name (str | Unset):
        email (str | Unset):
        phone (str | Unset):
        metadata (dict[str, Any] | Unset):
    """

    id: str | Unset = UNSET
    full_name: str | Unset = UNSET
    email: str | Unset = UNSET
    phone: str | Unset = UNSET
    metadata: dict[str, Any] | Unset = UNSET
    raw: dict[str, Any] = field(factory=dict, kw_only=True, repr=False)
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        data = unwrap_data(src_dict)
        d = dict(data)
        raw = dict(data)
        customer_id = pop_first(d, "id", "_id", "customer_id")
        return cls(
            id=str(customer_id) if customer_id not in (UNSET, None) else UNSET,
            full_name=pop_first(d, "full_name", "name"),
            email=d.pop("email", UNSET),
            phone=d.pop("phone", UNSET),
            metadata=d.pop("metadata", UNSET),
            raw=raw,
            additional_properties=d,
        )
