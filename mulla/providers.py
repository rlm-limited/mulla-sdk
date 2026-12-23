"""Phone number helpers: normalize an MSISDN and work out which wallet provider it belongs to

Mulla expects ``phone_number`` in E.164 form, plus sign included (``+2507XXXXXXXX``; the gateway rejects
``2507...``, ``07...`` and ``7...`` with "Invalid Phone Number"), and a ``provider``
of ``MTN_RW`` or ``AIRTEL_RW``. Rwandan mobile prefixes decide the provider:

====== =========
Prefix Provider
====== =========
078    MTN_RW
079    MTN_RW
072    AIRTEL_RW
073    AIRTEL_RW
====== =========
"""

from __future__ import annotations

import re

from .errors import UnknownProviderError
from .models.provider import Provider

RWANDA_COUNTRY_CODE = "250"

# Two digits after the country code (i.e. "78" in 25078XXXXXXX) -> provider
RWANDA_PREFIXES: dict[str, Provider] = {
    "78": Provider.MTN_RW,
    "79": Provider.MTN_RW,
    "72": Provider.AIRTEL_RW,
    "73": Provider.AIRTEL_RW,
}

_SEPARATORS = re.compile(r"[\s\-().]")


def local_msisdn(msisdn: str) -> str:
    """Return the 9-digit national part of a Rwandan mobile number (``7XXXXXXXX``)

    Accepts ``07XXXXXXXX``, ``7XXXXXXXX``, ``2507XXXXXXXX``, ``+2507XXXXXXXX`` and ``002507XXXXXXXX``,
    with or without spaces, dashes, dots or parentheses.

    Raises:
        ValueError: If the number is not a 9-digit Rwandan mobile number in any of those forms.
    """
    digits = _SEPARATORS.sub("", str(msisdn)).lstrip("+")
    if digits.startswith("00"):
        digits = digits[2:]

    if not digits.isdigit():
        raise ValueError(f"Not a phone number: {msisdn!r}")

    if len(digits) == 12 and digits.startswith(RWANDA_COUNTRY_CODE):
        local = digits[3:]
    elif len(digits) == 10 and digits.startswith("0"):
        local = digits[1:]
    elif len(digits) == 9:
        local = digits
    else:
        raise ValueError(f"Not a Rwandan mobile number: {msisdn!r}")

    if not local.startswith("7"):
        raise ValueError(f"Not a Rwandan mobile number: {msisdn!r}")

    return local


def normalize_msisdn(msisdn: str) -> str:
    """Normalize a Rwandan mobile number to Mulla's E.164 ``+2507XXXXXXXX`` format

    Accepts the same inputs as local_msisdn.

    Raises:
        ValueError: If the number is not a Rwandan mobile number.
    """
    return f"+{RWANDA_COUNTRY_CODE}{local_msisdn(msisdn)}"


def detect_provider(msisdn: str) -> Provider:
    """Work out the Mulla provider for a Rwandan mobile number

    Raises:
        ValueError: If the number cannot be normalized.
        UnknownProviderError: If the prefix belongs to no supported provider.
    """
    prefix = local_msisdn(msisdn)[:2]
    provider = RWANDA_PREFIXES.get(prefix)
    if provider is None:
        raise UnknownProviderError(
            f"No supported provider for {msisdn!r} (prefix 0{prefix}); "
            f"known prefixes: {', '.join('0' + p for p in sorted(RWANDA_PREFIXES))}"
        )
    return provider


def resolve_provider(msisdn: str, provider: Provider | str | None = None) -> Provider:
    """Return ``provider`` if given (or ``"auto"``-free), otherwise detect it from ``msisdn``

    Lets callers accept ``"auto"``, ``None``, ``"MTN_RW"``, ``"mtn_rw"`` or a Provider uniformly.
    """
    if provider is None or (isinstance(provider, str) and provider.strip().lower() in ("", "auto")):
        return detect_provider(msisdn)
    if isinstance(provider, Provider):
        return provider
    return Provider(provider.strip().upper())


__all__ = ["RWANDA_PREFIXES", "detect_provider", "local_msisdn", "normalize_msisdn", "resolve_provider"]
