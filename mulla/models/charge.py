from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define, field

from ..types import UNSET, Unset
from ._base import AdditionalPropertiesMixin, parse_enum, pop_first, unwrap_data
from .charge_status import ChargeStatus
from .provider import Provider

T = TypeVar("T", bound="Charge")


@define
class Charge(AdditionalPropertiesMixin):
    """A charge, as returned by ``initiate_charge``, ``get_charge`` and ``list_charges``

    Fields match the live gateway response (confirmed 2026-12-23). Keys not listed here are kept in
    additional_properties, and ``raw`` holds the dict exactly as Mulla sent it.

    Attributes:
        id (str | Unset): The charge id (UUID), used with ``get_charge``.
        status (ChargeStatus | str | Unset): PENDING, SUCCESSFUL, FAILED or EXPIRED. An unknown value is kept as str.
        amount (int | float | str | Unset): The amount requested. Example: 100.
        fee_amount (int | float | Unset): Mulla's fee. Example: 3.
        net_amount (int | float | Unset): amount + fee: what the payer is charged. Example: 103.
        currency (str | Unset):
        provider (Provider | str | Unset):
        phone_number (str | Unset): E.164. Example: +250788000000.
        reference (str | Unset): Mulla's human-readable reference. Example: CHG235006683886.
        reason (str | Unset): The reason sent on creation.
        metadata (dict[str, Any] | Unset): The metadata sent on creation; Mulla may add keys.
        failure_code (str | None | Unset): Why the charge failed, when it did.
        failure_message (str | None | Unset):
        gateway_response (Any | Unset): The provider's raw answer, once there is one.
        expires_at (str | Unset): When a PENDING charge turns EXPIRED (10 minutes after creation).
        created_at (str | Unset):
        updated_at (str | Unset):
    """

    id: str | Unset = UNSET
    status: ChargeStatus | str | Unset = UNSET
    amount: int | float | str | Unset = UNSET
    fee_amount: int | float | Unset = UNSET
    net_amount: int | float | Unset = UNSET
    currency: str | Unset = UNSET
    provider: Provider | str | Unset = UNSET
    phone_number: str | Unset = UNSET
    reference: str | Unset = UNSET
    reason: str | Unset = UNSET
    metadata: dict[str, Any] | Unset = UNSET
    failure_code: str | None | Unset = UNSET
    failure_message: str | None | Unset = UNSET
    gateway_response: Any = UNSET
    expires_at: str | Unset = UNSET
    created_at: str | Unset = UNSET
    updated_at: str | Unset = UNSET
    raw: dict[str, Any] = field(factory=dict, kw_only=True, repr=False)
    additional_properties: dict[str, Any] = field(factory=dict, kw_only=True)

    @property
    def is_terminal(self) -> bool:
        """Whether the charge reached a final status. An unknown status counts as not final."""
        return isinstance(self.status, ChargeStatus) and self.status.is_terminal

    @property
    def is_successful(self) -> bool:
        return self.status is ChargeStatus.SUCCESSFUL

    def to_dict(self) -> dict[str, Any]:
        return dict(self.raw)

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        data = unwrap_data(src_dict)
        # Some APIs nest the resource one level deeper, e.g. {"data": {"charge": {...}}}
        if isinstance(data, Mapping) and isinstance(data.get("charge"), Mapping):
            data = data["charge"]
        d = dict(data)
        raw = dict(data)
        charge_id = pop_first(d, "id", "_id", "charge_id")
        return cls(
            id=str(charge_id) if charge_id not in (UNSET, None) else UNSET,
            status=parse_enum(ChargeStatus, pop_first(d, "status", "charge_status")),
            amount=d.pop("amount", UNSET),
            fee_amount=d.pop("fee_amount", UNSET),
            net_amount=d.pop("net_amount", UNSET),
            currency=d.pop("currency", UNSET),
            provider=parse_enum(Provider, d.pop("provider", UNSET)),
            phone_number=pop_first(d, "phone_number", "phone", "msisdn"),
            reference=pop_first(d, "reference", "transaction_id", "provider_reference", "external_reference"),
            reason=d.pop("reason", UNSET),
            metadata=d.pop("metadata", UNSET),
            failure_code=d.pop("failure_code", UNSET),
            failure_message=d.pop("failure_message", UNSET),
            gateway_response=d.pop("gateway_response", UNSET),
            expires_at=d.pop("expires_at", UNSET),
            created_at=d.pop("created_at", UNSET),
            updated_at=d.pop("updated_at", UNSET),
            raw=raw,
            additional_properties=d,
        )
