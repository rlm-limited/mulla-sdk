"""Contains shared errors types that can be raised from API functions"""

from typing import Any


class UnexpectedStatus(Exception):
    """Raised by api functions when Mulla answers with a non-2xx status and Client.raise_on_unexpected_status is True"""

    def __init__(self, status_code: int, content: bytes):
        self.status_code = status_code
        self.content = content

        super().__init__(
            f"Unexpected status code: {status_code}\n\nResponse content:\n{content.decode(errors='ignore')}"
        )


class MullaAPIError(Exception):
    """A non-2xx answer from the Mulla gateway

    Raised by the ``sync()`` / ``asyncio()`` variant of every endpoint, and carried on
    ``Response.error`` by the ``*_detailed()`` variants.

    Attributes:
        status_code: The HTTP status code.
        message: The human-readable message Mulla returned, or a generic one if none was found.
        body: The decoded JSON body, or None if the body was not JSON.
        content: The raw response body.
    """

    def __init__(self, status_code: int, message: str, body: Any = None, content: bytes = b""):
        self.status_code = status_code
        self.message = message
        self.body = body
        self.content = content

        super().__init__(f"Mulla API error {status_code}: {message}")


class WebhookParseError(Exception):
    """Raised when an inbound Mulla webhook body cannot be parsed

    Retrying an unparseable payload cannot help, so callers should answer it with a 4xx rather than
    a 5xx that would make Mulla redeliver it.
    """

    def __init__(self, message: str, content: bytes | str | None = None):
        self.content = content

        super().__init__(message)


class UnknownProviderError(ValueError):
    """Raised when a mobile money provider cannot be worked out from an MSISDN"""


__all__ = ["MullaAPIError", "UnexpectedStatus", "UnknownProviderError", "WebhookParseError"]
