"""Request/response plumbing shared by every endpoint module"""

from __future__ import annotations

from collections.abc import Callable
from enum import Enum
from http import HTTPStatus
from typing import Any, TypeVar
from urllib.parse import quote
from uuid import uuid4

import httpx

from .. import errors
from ..client import AuthenticatedClient, Client
from ..types import Response, Unset

T = TypeVar("T")


def idempotency_key(key: str | Unset | None) -> str:
    """Return the caller's idempotency key, or a fresh UUID4"""
    if isinstance(key, Unset) or not key:
        return str(uuid4())
    return str(key)


def path_param(value: Any) -> str:
    """URL-encode a path parameter"""
    return quote(str(value), safe="")


def query(**params: Any) -> dict[str, Any]:
    """Build query parameters, dropping UNSET/None and turning enums and bools into strings"""
    out: dict[str, Any] = {}
    for key, value in params.items():
        if isinstance(value, Unset) or value is None:
            continue
        if isinstance(value, Enum):
            value = value.value
        elif isinstance(value, bool):
            value = "true" if value else "false"
        out[key] = value
    return out


def _decode(response: httpx.Response) -> Any:
    if not response.content:
        return None
    try:
        return response.json()
    except ValueError:
        return None


def _error_message(body: Any, response: httpx.Response) -> str:
    if isinstance(body, dict):
        for key in ("message", "error", "errors", "detail", "description"):
            value = body.get(key)
            if isinstance(value, list):
                value = "; ".join(str(v.get("message", v)) if isinstance(v, dict) else str(v) for v in value)
            if isinstance(value, dict):
                value = value.get("message") or str(value)
            if value:
                return str(value)
    text = response.text.strip()
    if text:
        return text[:500]
    try:
        return HTTPStatus(response.status_code).phrase
    except ValueError:
        return "Unknown error"


def build_response[T](
    *,
    client: AuthenticatedClient | Client,
    response: httpx.Response,
    parser: Callable[[Any], T],
) -> Response[T]:
    """Turn an httpx response into a Response: parsed model on 2xx, MullaAPIError on anything else"""
    body = _decode(response)
    parsed: T | None = None
    error: errors.MullaAPIError | None = None

    if 200 <= response.status_code < 300:
        parsed = parser(body) if body is not None else None
    else:
        if client.raise_on_unexpected_status:
            raise errors.UnexpectedStatus(response.status_code, response.content)
        error = errors.MullaAPIError(
            status_code=response.status_code,
            message=_error_message(body, response),
            body=body,
            content=response.content,
        )

    try:
        status = HTTPStatus(response.status_code)
    except ValueError:
        status = response.status_code  # type: ignore[assignment]

    return Response(status_code=status, content=response.content, headers=response.headers, parsed=parsed, error=error)


def send(client: AuthenticatedClient | Client, kwargs: dict[str, Any]) -> httpx.Response:
    return client.get_httpx_client().request(**kwargs)


async def asend(client: AuthenticatedClient | Client, kwargs: dict[str, Any]) -> httpx.Response:
    return await client.get_async_httpx_client().request(**kwargs)


def raw(body: Any) -> Any:
    """Parser for endpoints whose answer is returned as decoded JSON"""
    return body
