from enum import StrEnum


class Provider(StrEnum):
    """The mobile money wallet Mulla charges or pays out to"""

    MTN_RW = "MTN_RW"
    AIRTEL_RW = "AIRTEL_RW"
