from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, pop_first, unwrap_data

T = TypeVar("T", bound="WebhookConfig")


@define
class WebhookConfig(AdditionalPropertiesMixin):
    """The merchant's webhook configuration

    Attributes:
        id (str | Unset):
        url (str | Unset): Where Mulla posts events.
        is_active (bool | Unset):
        secret (str | Unset): The signing secret, if Mulla returns it (e.g. on create or rotate).
    """

    id: str | Unset = UNSET
    url: str | Unset = UNSET
    is_active: bool | Unset = UNSET
    secret: str | Unset = UNSET
    raw: dict[str, Any] = field(factory=dict, kw_only=True, repr=False)
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        data = unwrap_data(src_dict)
        if not isinstance(data, Mapping):
            return cls(raw={"data": data})
        d = dict(data)
        raw = dict(data)
        webhook_id = pop_first(d, "id", "_id")
        return cls(
            id=str(webhook_id) if webhook_id not in (UNSET, None) else UNSET,
            url=d.pop("url", UNSET),
            is_active=d.pop("is_active", UNSET),
            secret=pop_first(d, "secret", "webhook_secret", "signing_secret"),
            raw=raw,
            additional_properties=d,
        )
