from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define

T = TypeVar("T", bound="CustomerRef")


@define
class CustomerRef:
    """A reference to an existing merchant customer

    Attributes:
        id (str): The merchant customer id returned by ``create_customer``.
    """

    id: str

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id}

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        return cls(id=src_dict["id"])
