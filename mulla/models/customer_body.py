from __future__ import annotations

from typing import Any

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, build_body


@define
class CustomerBody(AdditionalPropertiesMixin):
    """Body of ``POST /v1/customers`` and ``PATCH /v1/customers/{id}``. Every field is optional on update.

    Attributes:
        full_name (str | Unset): Example: Jean Uwimana.
        email (str | Unset):
        phone (str | Unset): Example: +250788111111.
        address (str | Unset):
        company_name (str | Unset):
        country_of_origin (str | Unset): ISO country code. Example: RW.
        city (str | Unset):
        metadata (dict[str, Any] | Unset):
    """

    full_name: str | Unset = UNSET
    email: str | Unset = UNSET
    phone: str | Unset = UNSET
    address: str | Unset = UNSET
    company_name: str | Unset = UNSET
    country_of_origin: str | Unset = UNSET
    city: str | Unset = UNSET
    metadata: dict[str, Any] | Unset = UNSET
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return build_body(
            self.additional_properties,
            {
                "full_name": self.full_name,
                "email": self.email,
                "phone": self.phone,
                "address": self.address,
                "company_name": self.company_name,
                "country_of_origin": self.country_of_origin,
                "city": self.city,
                "metadata": self.metadata,
            },
        )
