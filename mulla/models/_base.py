"""Shared plumbing for the models

Mulla's Postman collection documents request bodies but no response bodies, so response models are
deliberately lenient: they type the fields we are confident about and keep everything else in
``additional_properties`` (also reachable with ``model["key"]``). ``raw`` always holds the full dict
Mulla sent, so nothing is ever lost while the shapes are being confirmed.
"""

from __future__ import annotations

from collections.abc import Mapping
from enum import Enum
from typing import Any

from ..types import UNSET, Unset

# Keys that, next to "data", mark a response envelope rather than a resource with a "data" field.
_ENVELOPE_KEYS = {
    "data",
    "message",
    "status",
    "success",
    "statusCode",
    "status_code",
    "code",
    "meta",
    "error",
    "errors",
}


def unwrap_data(payload: Any) -> Any:
    """Return ``payload["data"]`` when the payload is a ``{"data": ...}`` envelope, else the payload"""
    if isinstance(payload, Mapping) and "data" in payload and set(payload) <= _ENVELOPE_KEYS | {"pagination", "links"}:
        return payload["data"]
    return payload


def pop_first(d: dict[str, Any], *keys: str, default: Any = UNSET) -> Any:
    """Pop and return the first of ``keys`` present in ``d``"""
    for key in keys:
        if key in d:
            return d.pop(key)
    return default


def serialize(value: Any) -> Any:
    """Turn models, enums and containers into JSON-ready values, dropping UNSET entries"""
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Mapping):
        return {k: serialize(v) for k, v in value.items() if not isinstance(v, Unset)}
    if isinstance(value, list | tuple):
        return [serialize(v) for v in value]
    return value


def build_body(additional: Mapping[str, Any], fields: Mapping[str, Any]) -> dict[str, Any]:
    """Merge declared fields over additional properties, skipping UNSET ones"""
    body: dict[str, Any] = {k: serialize(v) for k, v in additional.items()}
    body.update({k: serialize(v) for k, v in fields.items() if not isinstance(v, Unset)})
    return body


def parse_enum(enum_cls: type[Enum], value: Any) -> Any:
    """Parse ``value`` into ``enum_cls`` when it matches, otherwise keep the raw value"""
    if value is UNSET or value is None or isinstance(value, enum_cls):
        return value
    try:
        return enum_cls(str(value).upper())
    except ValueError:
        return value


class AdditionalPropertiesMixin:
    """Dict-style access to the keys a model does not declare"""

    additional_properties: dict[str, Any]

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
