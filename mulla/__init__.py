"""A client library for the Mulla payment gateway"""

from ._version import __version__
from .client import AuthenticatedClient, Client
from .errors import MullaAPIError, UnexpectedStatus, UnknownProviderError, WebhookParseError
from .models import ChargeStatus, Currency, Provider
from .polling import await_charge, wait_for_charge
from .providers import detect_provider, local_msisdn, normalize_msisdn, resolve_provider
from .webhook import (
    WebhookHandler,
    WebhookResult,
    aconfirm_charge,
    confirm_charge,
    hmac_sha256_verifier,
    parse_webhook,
)

__all__ = (
    "AuthenticatedClient",
    "ChargeStatus",
    "Client",
    "Currency",
    "MullaAPIError",
    "Provider",
    "UnexpectedStatus",
    "UnknownProviderError",
    "WebhookHandler",
    "WebhookParseError",
    "WebhookResult",
    "__version__",
    "aconfirm_charge",
    "await_charge",
    "confirm_charge",
    "detect_provider",
    "hmac_sha256_verifier",
    "local_msisdn",
    "normalize_msisdn",
    "parse_webhook",
    "resolve_provider",
    "wait_for_charge",
)
