from __future__ import annotations

from typing import Any

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, build_body


@define
class WebhookConfigBody(AdditionalPropertiesMixin):
    """Body of ``POST /v1/webhooks`` and ``PATCH /v1/webhooks``

    Attributes:
        url (str | Unset): The public HTTPS URL Mulla posts payment events to.
        is_active (bool | Unset): Whether delivery is enabled.
    """

    url: str | Unset = UNSET
    is_active: bool | Unset = UNSET
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return build_body(self.additional_properties, {"url": self.url, "is_active": self.is_active})
