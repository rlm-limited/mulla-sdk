from enum import StrEnum


class ChargeStatus(StrEnum):
    """The status of a charge, as accepted by ``GET /v1/charges?status=``"""

    PENDING = "PENDING"
    SUCCESSFUL = "SUCCESSFUL"
    FAILED = "FAILED"
    EXPIRED = "EXPIRED"

    @property
    def is_terminal(self) -> bool:
        """Whether the charge can no longer change (anything but PENDING)"""
        return self is not ChargeStatus.PENDING

    @property
    def is_successful(self) -> bool:
        return self is ChargeStatus.SUCCESSFUL
