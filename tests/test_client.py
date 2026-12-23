import uuid

import httpx
import pytest

from mulla import AuthenticatedClient
from mulla.api.charges import get_charge
from mulla.client import default_device_id


def _capture(**client_kwargs):
    seen = {}

    def handler(request):
        seen.update(request.headers)
        return httpx.Response(200, json={"data": {"id": "ch_1", "status": "PENDING"}})

    client = AuthenticatedClient(
        base_url="https://mulla.test/", httpx_args={"transport": httpx.MockTransport(handler)}, **client_kwargs
    )
    get_charge.sync(client=client, charge_id="ch_1")
    return client, seen


def test_api_key_mode_sends_only_x_api_secret_and_device_headers():
    """An API key goes in x-api-secret and no Authorization header is sent (Mulla rejects both)"""
    client, seen = _capture(api_secret="sk_test_456")

    assert client.auth_mode == "api_key"
    assert seen["x-api-secret"] == "sk_test_456"
    assert "authorization" not in seen
    for header in ("x-platform", "x-device-id", "user-agent", "x-os-name", "x-app-version", "x-lang"):
        assert seen.get(header), header
    assert seen["user-agent"].startswith("mulla-sdk-python/")
    assert uuid.UUID(seen["x-device-id"]).version == 4  # Mulla requires a UUID v4
    assert seen["x-device-id"] == default_device_id()  # stable across clients


def test_jwt_mode_sends_only_bearer():
    client, seen = _capture(token="eyJ.jwt")
    assert client.auth_mode == "jwt"
    assert seen["authorization"] == "Bearer eyJ.jwt"
    assert "x-api-secret" not in seen


@pytest.mark.parametrize("kwargs", [{}, {"api_secret": "sk", "token": "jwt"}])
def test_exactly_one_credential_required(kwargs):
    with pytest.raises(ValueError):
        AuthenticatedClient(base_url="https://mulla.test", **kwargs)


def test_header_overrides_win_over_defaults():
    _, seen = _capture(api_secret="sk", headers={"x-platform": "evstation", "x-device-id": "dev-1"})
    assert seen["x-platform"] == "evstation"
    assert seen["x-device-id"] == "dev-1"


def test_from_env(monkeypatch):
    monkeypatch.setenv("MULLA_BASE_URL", '"https://mulla.test"')
    monkeypatch.delenv("MULLA_ACCESS_TOKEN", raising=False)
    monkeypatch.setenv("MULLA_API_SECRET", "sk_test_sec")
    monkeypatch.setenv("MULLA_TIMEOUT", "12")
    monkeypatch.setenv("MULLA_HEADER_DEVICE_ID", "station-42")

    client = AuthenticatedClient.from_env()
    headers = client._all_headers()

    assert client.base_url == "https://mulla.test"
    assert client.api_secret == "sk_test_sec"
    assert client.token is None
    assert headers["x-device-id"] == "station-42"
    assert headers["x-api-secret"] == "sk_test_sec"
    assert "Authorization" not in headers


def test_from_env_rejects_both_credentials(monkeypatch):
    monkeypatch.setenv("MULLA_BASE_URL", "https://mulla.test")
    monkeypatch.setenv("MULLA_API_SECRET", "sk")
    monkeypatch.setenv("MULLA_ACCESS_TOKEN", "jwt")
    with pytest.raises(ValueError, match="only one"):
        AuthenticatedClient.from_env()


def test_from_env_missing(monkeypatch):
    monkeypatch.delenv("MULLA_BASE_URL", raising=False)
    monkeypatch.delenv("MULLA_ACCESS_TOKEN", raising=False)
    with pytest.raises(ValueError, match="MULLA_BASE_URL"):
        AuthenticatedClient.from_env()
