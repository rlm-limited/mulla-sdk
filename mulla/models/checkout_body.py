from __future__ import annotations

from typing import Any

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, build_body
from .billing_details import BillingDetails
from .currency import Currency
from .customer_ref import CustomerRef
from .shipping_details import ShippingDetails


@define
class CheckoutBody(AdditionalPropertiesMixin):
    """Body of ``POST /v1/charges/checkout`` - a hosted checkout the payer completes themselves

    Attributes:
        amount (int | float): Example: 1000.
        success_url (str): Where the payer is sent after paying.
        cancel_url (str): Where the payer is sent after cancelling.
        currency (Currency | str): Example: RWF.
        reason, application, notes, billing_details, shipping_details, metadata, customer:
            As for InitiateChargeBody.
    """

    amount: int | float
    success_url: str
    cancel_url: str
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
                "amount": self.amount,
                "success_url": self.success_url,
                "cancel_url": self.cancel_url,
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
