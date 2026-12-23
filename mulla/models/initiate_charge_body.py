from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, build_body, parse_enum
from .billing_details import BillingDetails
from .currency import Currency
from .customer_ref import CustomerRef
from .provider import Provider
from .shipping_details import ShippingDetails

T = TypeVar("T", bound="InitiateChargeBody")


@define
class InitiateChargeBody(AdditionalPropertiesMixin):
    """Body of ``POST /v1/charges/initiate`` - a direct charge (USSD push) to a mobile wallet

    Attributes:
        provider (Provider): MTN_RW or AIRTEL_RW. See providers.detect_provider.
        amount (int | float): Amount to charge, in the currency's major unit. Minimum 10. Example: 1000.
        phone_number (str): Payer MSISDN in E.164, ``+`` included. Example: +250788000000.
            See providers.normalize_msisdn.
        currency (Currency | str): Example: RWF.
        reason (str | Unset): Short description shown to the payer. Example: Order 1001.
        application (str | Unset): Which of your applications created the charge. Example: dashboard.
        notes (str | Unset): Free-text notes.
        billing_details (BillingDetails | Unset):
        shipping_details (ShippingDetails | Unset):
        metadata (dict[str, Any] | Unset): Your own key/values, e.g. your order or top-up reference.
        customer (CustomerRef | Unset): An existing merchant customer.
    """

    provider: Provider | str
    amount: int | float
    phone_number: str
    currency: Currency | str = Currency.RWF
    reason: str | Unset = UNSET
    application: str | Unset = UNSET
    notes: str | Unset = UNSET
    billing_details: BillingDetails | Unset = UNSET
    shipping_details: ShippingDetails | Unset = UNSET
    metadata: dict[str, Any] | Unset = UNSET
    customer: CustomerRef | Unset = UNSET
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        return build_body(
            self.additional_properties,
            {
                "provider": self.provider,
                "amount": self.amount,
                "phone_number": self.phone_number,
                "currency": self.currency,
                "reason": self.reason,
                "application": self.application,
                "notes": self.notes,
                "billing_details": self.billing_details,
                "shipping_details": self.shipping_details,
                "metadata": self.metadata,
                "customer": self.customer,
            },
        )

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        billing = d.pop("billing_details", UNSET)
        shipping = d.pop("shipping_details", UNSET)
        customer = d.pop("customer", UNSET)
        return cls(
            provider=parse_enum(Provider, d.pop("provider")),
            amount=d.pop("amount"),
            phone_number=d.pop("phone_number"),
            currency=parse_enum(Currency, d.pop("currency", Currency.RWF)),
            reason=d.pop("reason", UNSET),
            application=d.pop("application", UNSET),
            notes=d.pop("notes", UNSET),
            billing_details=BillingDetails.from_dict(billing) if isinstance(billing, Mapping) else UNSET,
            shipping_details=ShippingDetails.from_dict(shipping) if isinstance(shipping, Mapping) else UNSET,
            metadata=d.pop("metadata", UNSET),
            customer=CustomerRef.from_dict(customer) if isinstance(customer, Mapping) else UNSET,
            additional_properties=d,
        )
