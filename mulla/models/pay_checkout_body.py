from __future__ import annotations

from typing import Any

from attrs import define, field

from ._base import AdditionalPropertiesMixin, build_body
from .provider import Provider


@define
class PayCheckoutBody(AdditionalPropertiesMixin):
    """Body of ``POST /v1/checkout/{id}/pay``

    Attributes:
        provider (Provider): MTN_RW or AIRTEL_RW.
        phone_number (str): Payer MSISDN in E.164, ``+`` included. Example: +250788000000.
    """

    provider: Provider | str
    phone_number: str
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return build_body(self.additional_properties, {"provider": self.provider, "phone_number": self.phone_number})
