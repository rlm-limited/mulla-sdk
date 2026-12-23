import pytest

from mulla import Provider, UnknownProviderError, detect_provider, local_msisdn, normalize_msisdn, resolve_provider


@pytest.mark.parametrize(
    "raw",
    ["0788123456", "788123456", "250788123456", "+250788123456", "00250788123456", "+250 788 123 456", "078-812-3456"],
)
def test_normalize_msisdn(raw):
    assert normalize_msisdn(raw) == "+250788123456"
    assert local_msisdn(raw) == "788123456"


@pytest.mark.parametrize("raw", ["", "abc", "12345", "0288123456", "256788123456", "07881234567"])
def test_normalize_msisdn_rejects(raw):
    with pytest.raises(ValueError):
        normalize_msisdn(raw)


@pytest.mark.parametrize(
    "raw, provider",
    [
        ("0788123456", Provider.MTN_RW),
        ("0798123456", Provider.MTN_RW),
        ("250728123456", Provider.AIRTEL_RW),
        ("+250738123456", Provider.AIRTEL_RW),
    ],
)
def test_detect_provider(raw, provider):
    assert detect_provider(raw) is provider


def test_detect_provider_unknown_prefix():
    with pytest.raises(UnknownProviderError, match="075"):
        detect_provider("0758123456")


def test_resolve_provider():
    assert resolve_provider("0728123456", "auto") is Provider.AIRTEL_RW
    assert resolve_provider("0728123456", None) is Provider.AIRTEL_RW
    assert resolve_provider("0728123456", "mtn_rw") is Provider.MTN_RW  # explicit override wins
    assert resolve_provider("0728123456", Provider.MTN_RW) is Provider.MTN_RW
    with pytest.raises(ValueError):
        resolve_provider("0728123456", "VODAFONE")
