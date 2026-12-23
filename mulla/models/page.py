from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

from attrs import define, field

ItemT = TypeVar("ItemT")

# Keys a paginated payload may keep its list under
_LIST_KEYS = ("items", "rows", "docs", "results", "records", "data")


def _find_list(payload: Any) -> tuple[list[Any], dict[str, Any]]:
    """Return the item list of a paginated payload and the remaining keys as meta"""
    if isinstance(payload, list):
        return payload, {}
    if not isinstance(payload, Mapping):
        return [], {}
    for key in _LIST_KEYS:
        value = payload.get(key)
        if isinstance(value, list):
            return value, {k: v for k, v in payload.items() if k != key}
        if key == "data" and isinstance(value, Mapping):
            items, inner_meta = _find_list(value)
            outer = {k: v for k, v in payload.items() if k != "data"}
            return items, {**outer, **inner_meta}
    return [], dict(payload)


@define
class Page[ItemT]:
    """A page of a list endpoint

    Mulla's list response shape is not documented, so the item list is searched for under ``data``,
    ``items``, ``rows``, ``docs``, ``results`` or ``records`` (one level deep). Every other key, e.g.
    pagination totals, ends up in ``meta``.

    Attributes:
        items (list[ItemT]): The parsed items.
        meta (dict[str, Any]): Pagination and other keys next to the list.
        raw (Any): The full decoded response.
    """

    items: list[ItemT]
    meta: dict[str, Any] = field(factory=dict)
    raw: Any = field(default=None, repr=False)

    def __iter__(self):
        return iter(self.items)

    def __len__(self) -> int:
        return len(self.items)

    @classmethod
    def from_payload(cls, payload: Any, item_parser: Callable[[Mapping[str, Any]], ItemT]) -> Page[ItemT]:
        items, meta = _find_list(payload)
        return cls(
            items=[item_parser(item) if isinstance(item, Mapping) else item for item in items],
            meta=meta,
            raw=payload,
        )
