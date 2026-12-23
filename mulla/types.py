"""Contains some shared types for properties"""

from collections.abc import MutableMapping
from http import HTTPStatus
from typing import TYPE_CHECKING, Literal, TypeVar

from attrs import define

if TYPE_CHECKING:
    from .errors import MullaAPIError


class Unset:
    def __bool__(self) -> Literal[False]:
        return False

    def __repr__(self) -> str:
        return "UNSET"


UNSET: Unset = Unset()

T = TypeVar("T")


@define
class Response[T]:
    """A response from an endpoint

    Attributes:
        status_code: The HTTP status Mulla answered with.
        content: The raw response body.
        headers: The response headers.
        parsed: The parsed model for a 2xx response, otherwise None.
        error: The parsed error for a non-2xx response, otherwise None.
    """

    status_code: HTTPStatus
    content: bytes
    headers: MutableMapping[str, str]
    parsed: T | None
    error: "MullaAPIError | None" = None

    @property
    def ok(self) -> bool:
        """Whether Mulla answered with a 2xx status"""
        return 200 <= int(self.status_code) < 300

    def raise_for_error(self) -> "Response[T]":
        """Raise the MullaAPIError carried by a non-2xx response, otherwise return self"""
        if self.error is not None:
            raise self.error
        return self


__all__ = ["UNSET", "Response", "Unset"]
