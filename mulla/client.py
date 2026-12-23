"""HTTP clients for the Mulla gateway

Mulla authenticates a request with **exactly one** credential and rejects a request that carries both
(``400 AUTH_CREDENTIALS_AMBIGUOUS: Send either a JWT or an API key, not both``):

- **API key** (server-to-server, what EVStation uses): the merchant API key (``sk_live_...`` / ``sk_test_...``),
  sent as ``x-api-secret``. Mulla also accepts it as ``x-api-key``.
- **JWT** (a dashboard user session): sent as ``Authorization: Bearer <jwt>``.

The Postman collection shows both headers on every request; that only works there because one of them is
left empty. ``AuthenticatedClient`` sends just one. Every request also carries ten device headers
(``x-platform``, ``x-device-id``, ``user-agent``, ...) with server-friendly defaults that can be overridden with
``headers=`` or the ``MULLA_HEADER_*`` environment variables (see ``from_env``).
"""

from __future__ import annotations

import hashlib
import os
import platform
import ssl
import uuid
from typing import Any, Self

import httpx
from attrs import define, evolve, field

from ._version import __version__

# The device headers the Postman collection sends on every request, with defaults suitable for a
# server-to-server integration. Keys are the header names; MULLA_HEADER_<NAME> overrides each one,
# e.g. MULLA_HEADER_DEVICE_ID for x-device-id.
_DEVICE_HEADER_ENV = {
    "x-platform": "PLATFORM",
    "x-device-id": "DEVICE_ID",
    "user-agent": "USER_AGENT",
    "x-os-name": "OS_NAME",
    "x-os-version": "OS_VERSION",
    "x-device-type": "DEVICE_TYPE",
    "x-timezone": "TIMEZONE",
    "x-network-type": "NETWORK_TYPE",
    "x-app-version": "APP_VERSION",
    "x-lang": "LANG",
}


def default_device_id() -> str:
    """A stable UUID v4 for this machine

    Mulla rejects an ``x-device-id`` that is not a UUID v4. Deriving it from the hostname (with the version
    and variant bits of v4) keeps it the same across runs, so Mulla's logs show one device per server.
    """
    digest = hashlib.sha256(f"mulla-sdk:{platform.node() or 'server'}".encode()).digest()
    return str(uuid.UUID(bytes=digest[:16], version=4))


def default_device_headers() -> dict[str, str]:
    """The device headers sent when the caller does not override them"""
    return {
        "x-platform": "server",
        "x-device-id": default_device_id(),
        "user-agent": f"mulla-sdk-python/{__version__}",
        "x-os-name": platform.system() or "unknown",
        "x-os-version": platform.release() or "unknown",
        "x-device-type": "server",
        "x-timezone": "Africa/Kigali",
        "x-network-type": "wired",
        "x-app-version": __version__,
        "x-lang": "en",
    }


def _env(name: str) -> str | None:
    value = os.getenv(name)
    if value is None:
        return None
    value = value.strip().strip('"').strip("'")
    return value or None


@define
class Client:
    """A client for Mulla endpoints that need no merchant credentials

    The following are accepted as keyword arguments and will be used to construct httpx Clients internally:

        ``base_url``: The base URL for the API, e.g. ``https://<mulla-host>``. Paths such as ``/v1/charges``
        are appended to it.

        ``cookies``: A dictionary of cookies to be sent with every request

        ``headers``: A dictionary of headers to be sent with every request. They are merged over the
        default device headers.

        ``timeout``: The maximum amount of a time a request can take, in seconds or as an httpx.Timeout.
        API functions will raise httpx.TimeoutException if this is exceeded.

        ``verify_ssl``: Whether or not to verify the SSL certificate of the API server.

        ``follow_redirects``: Whether or not to follow redirects. Default value is False.

        ``httpx_args``: Additional arguments passed to the ``httpx.Client`` and ``httpx.AsyncClient`` constructors,
        e.g. ``{"transport": httpx.MockTransport(...)}`` in tests.

    Attributes:
        raise_on_unexpected_status: Raise errors.UnexpectedStatus from the ``*_detailed`` functions on a non-2xx
            answer instead of returning it. The ``sync`` / ``asyncio`` functions always raise errors.MullaAPIError.
    """

    raise_on_unexpected_status: bool = field(default=False, kw_only=True)
    _base_url: str = field(alias="base_url", converter=lambda url: str(url).rstrip("/"))
    _cookies: dict[str, str] = field(factory=dict, kw_only=True, alias="cookies")
    _headers: dict[str, str] = field(factory=dict, kw_only=True, alias="headers")
    _timeout: httpx.Timeout | float | None = field(default=30.0, kw_only=True, alias="timeout")
    _verify_ssl: str | bool | ssl.SSLContext = field(default=True, kw_only=True, alias="verify_ssl")
    _follow_redirects: bool = field(default=False, kw_only=True, alias="follow_redirects")
    _httpx_args: dict[str, Any] = field(factory=dict, kw_only=True, alias="httpx_args")
    _client: httpx.Client | None = field(default=None, init=False)
    _async_client: httpx.AsyncClient | None = field(default=None, init=False)

    @property
    def base_url(self) -> str:
        return self._base_url

    def _all_headers(self) -> dict[str, str]:
        """Default device headers, overridden by the caller's headers"""
        return {**default_device_headers(), **self._headers}

    def with_headers(self, headers: dict[str, str]) -> Self:
        """Get a new client matching this one with additional headers"""
        if self._client is not None:
            self._client.headers.update(headers)
        if self._async_client is not None:
            self._async_client.headers.update(headers)
        return evolve(self, headers={**self._headers, **headers})

    def with_cookies(self, cookies: dict[str, str]) -> Self:
        """Get a new client matching this one with additional cookies"""
        if self._client is not None:
            self._client.cookies.update(cookies)
        if self._async_client is not None:
            self._async_client.cookies.update(cookies)
        return evolve(self, cookies={**self._cookies, **cookies})

    def with_timeout(self, timeout: httpx.Timeout | float) -> Self:
        """Get a new client matching this one with a new timeout configuration"""
        if self._client is not None:
            self._client.timeout = httpx.Timeout(timeout)
        if self._async_client is not None:
            self._async_client.timeout = httpx.Timeout(timeout)
        return evolve(self, timeout=timeout)

    def set_httpx_client(self, client: httpx.Client) -> Self:
        """Manually set the underlying httpx.Client

        **NOTE**: This will override any other settings on the client, including cookies, headers, and timeout.
        """
        self._client = client
        return self

    def get_httpx_client(self) -> httpx.Client:
        """Get the underlying httpx.Client, constructing a new one if not previously set"""
        if self._client is None:
            self._client = httpx.Client(
                base_url=self._base_url,
                cookies=self._cookies,
                headers=self._all_headers(),
                timeout=self._timeout,
                verify=self._verify_ssl,
                follow_redirects=self._follow_redirects,
                **self._httpx_args,
            )
        return self._client

    def __enter__(self) -> Self:
        """Enter a context manager for self.client—you cannot enter twice (see httpx docs)"""
        self.get_httpx_client().__enter__()
        return self

    def __exit__(self, *args: Any, **kwargs: Any) -> None:
        """Exit a context manager for internal httpx.Client (see httpx docs)"""
        self.get_httpx_client().__exit__(*args, **kwargs)

    def set_async_httpx_client(self, async_client: httpx.AsyncClient) -> Self:
        """Manually set the underlying httpx.AsyncClient

        **NOTE**: This will override any other settings on the client, including cookies, headers, and timeout.
        """
        self._async_client = async_client
        return self

    def get_async_httpx_client(self) -> httpx.AsyncClient:
        """Get the underlying httpx.AsyncClient, constructing a new one if not previously set"""
        if self._async_client is None:
            self._async_client = httpx.AsyncClient(
                base_url=self._base_url,
                cookies=self._cookies,
                headers=self._all_headers(),
                timeout=self._timeout,
                verify=self._verify_ssl,
                follow_redirects=self._follow_redirects,
                **self._httpx_args,
            )
        return self._async_client

    async def __aenter__(self) -> Self:
        """Enter a context manager for underlying httpx.AsyncClient—you cannot enter twice (see httpx docs)"""
        await self.get_async_httpx_client().__aenter__()
        return self

    async def __aexit__(self, *args: Any, **kwargs: Any) -> None:
        """Exit a context manager for underlying httpx.AsyncClient (see httpx docs)"""
        await self.get_async_httpx_client().__aexit__(*args, **kwargs)

    def close(self) -> None:
        """Close the underlying sync httpx.Client, if one was created"""
        if self._client is not None:
            self._client.close()


@define
class AuthenticatedClient(Client):
    """A Client authenticated with a merchant's Mulla credential

    Give exactly one of ``api_secret`` or ``token``.

    Attributes:
        api_secret: The merchant API key (``sk_live_...`` / ``sk_test_...``), sent as ``x-api-secret``. Use this for
            server-to-server integrations.
        token: A dashboard JWT, sent as ``Authorization: Bearer <token>``.
        prefix: The prefix to use for the Authorization header.
        auth_header_name: The name of the Authorization header.
        api_key_header_name: The header the API key is sent in.

    Raises:
        ValueError: If neither or both of api_secret and token are given.
    """

    api_secret: str | None = field(default=None, kw_only=True)
    token: str | None = field(default=None, kw_only=True)
    prefix: str = field(default="Bearer", kw_only=True)
    auth_header_name: str = field(default="Authorization", kw_only=True)
    api_key_header_name: str = field(default="x-api-secret", kw_only=True)

    def __attrs_post_init__(self) -> None:
        if self.api_secret and self.token:
            raise ValueError(
                "Give either api_secret (merchant API key) or token (dashboard JWT), not both: "
                "Mulla rejects requests that carry both"
            )
        if not self.api_secret and not self.token:
            raise ValueError("Give api_secret (merchant API key, sk_...) or token (dashboard JWT)")

    @property
    def auth_mode(self) -> str:
        """``"api_key"`` or ``"jwt"``"""
        return "api_key" if self.api_secret else "jwt"

    def _all_headers(self) -> dict[str, str]:
        headers = super()._all_headers()
        if self.api_secret:
            headers[self.api_key_header_name] = self.api_secret
        else:
            headers[self.auth_header_name] = f"{self.prefix} {self.token}" if self.prefix else str(self.token)
        return headers

    @classmethod
    def from_env(cls, *, prefix: str = "MULLA_", **kwargs: Any) -> AuthenticatedClient:
        """Build a client from environment variables

        Reads ``MULLA_BASE_URL`` and one credential: ``MULLA_API_SECRET`` (merchant API key, preferred) or
        ``MULLA_ACCESS_TOKEN`` (dashboard JWT). Optionally ``MULLA_TIMEOUT`` and ``MULLA_HEADER_<NAME>`` device
        header overrides. Load a ``.env`` file yourself first (e.g. with python-dotenv) if that is where they live.

        Args:
            prefix: The environment variable prefix, ``MULLA_`` by default.
            **kwargs: Passed through to the constructor and win over the environment.

        Raises:
            ValueError: If the base URL is missing, or if neither or both credentials are set.
        """
        options: dict[str, Any] = {
            "base_url": _env(f"{prefix}BASE_URL"),
            "api_secret": _env(f"{prefix}API_SECRET"),
            "token": _env(f"{prefix}ACCESS_TOKEN"),
        }
        headers = {
            header: value
            for header, suffix in _DEVICE_HEADER_ENV.items()
            if (value := _env(f"{prefix}HEADER_{suffix}"))
        }
        headers.update(kwargs.pop("headers", {}))
        options["headers"] = headers
        timeout = _env(f"{prefix}TIMEOUT")
        if timeout:
            options["timeout"] = float(timeout)
        options.update(kwargs)

        if not options["base_url"]:
            raise ValueError(f"Missing environment variable: {prefix}BASE_URL")
        if options["api_secret"] and options["token"]:
            raise ValueError(
                f"Set only one of {prefix}API_SECRET (merchant API key) and {prefix}ACCESS_TOKEN (dashboard JWT): "
                "Mulla rejects requests that carry both"
            )
        if not options["api_secret"] and not options["token"]:
            raise ValueError(f"Missing environment variable: {prefix}API_SECRET (merchant API key, sk_...)")
        return cls(**options)


__all__ = ["AuthenticatedClient", "Client", "default_device_headers", "default_device_id"]
