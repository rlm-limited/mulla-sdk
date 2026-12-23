from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, parse_enum, pop_first
from .charge import Charge
from .charge_status import ChargeStatus

T = TypeVar("T", bound="WebhookEvent")


@define
class WebhookEvent(AdditionalPropertiesMixin):
    """An inbound webhook delivery from Mulla

    The payload is not documented. This model accepts the common shapes - ``{"event": ..., "data": {...}}``,
    ``{"type": ..., "data": {...}}`` or a bare resource - and exposes the two things an integration needs:
    the charge id and the status. Confirm the real outcome with ``webhook.confirm_charge`` rather than
    trusting the payload until Mulla's signature scheme is known.

    Attributes:
        event (str | Unset): The event name, e.g. ``charge.successful``, if Mulla sends one.
        data (dict[str, Any]): The resource the event is about (the whole payload if there is no ``data`` key).
        raw (dict[str, Any]): The payload exactly as received.
    """

    event: str | Unset = UNSET
    data: dict[str, Any] = field(factory=dict)
    raw: dict[str, Any] = field(factory=dict, kw_only=True, repr=False)
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    @property
    def charge(self) -> Charge:
        """``data`` parsed as a Charge"""
        return Charge.from_dict(self.data)

    @property
    def charge_id(self) -> str | None:
        """The charge id, from ``data`` or the top level"""
        for source in (self.data, self.raw):
            for key in ("charge_id", "id", "_id", "reference_id"):
                value = source.get(key)
                if value not in (None, ""):
                    return str(value)
        return None

    @property
    def status(self) -> ChargeStatus | str | None:
        """The charge status, from ``data``, the top level, or the suffix of the event name"""
        for source in (self.data, self.raw):
            for key in ("status", "charge_status"):
                value = source.get(key)
                if isinstance(value, str) and value:
                    return parse_enum(ChargeStatus, value)
        if isinstance(self.event, str) and "." in self.event:
            parsed = parse_enum(ChargeStatus, self.event.rsplit(".", 1)[1])
            if isinstance(parsed, ChargeStatus):
                return parsed
        return None

    @property
    def metadata(self) -> dict[str, Any]:
        value = self.data.get("metadata")
        return value if isinstance(value, dict) else {}

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        event = pop_first(d, "event", "type", "event_type")
        data = d.pop("data", None)
        if not isinstance(data, Mapping):
            data = {k: v for k, v in src_dict.items() if k not in ("event", "type", "event_type")}
        return cls(event=event, data=dict(data), raw=dict(src_dict), additional_properties=d)
