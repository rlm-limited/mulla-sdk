from mulla import ChargeStatus, wait_for_charge

from .conftest import json_response


def test_wait_for_charge_until_terminal(make_client):
    statuses = iter(["PENDING", "PENDING", "SUCCESSFUL"])
    client, rec = make_client(lambda r: json_response(200, {"id": "ch", "status": next(statuses)}))
    polled = []

    final = wait_for_charge(client, "ch", interval=0, timeout=5, on_poll=lambda c: polled.append(c.status))

    assert final.status is ChargeStatus.SUCCESSFUL
    assert len(rec.requests) == 3
    assert polled[-1] is ChargeStatus.SUCCESSFUL


def test_wait_for_charge_timeout_returns_last_state(make_client):
    client, _ = make_client(lambda r: json_response(200, {"id": "ch", "status": "PENDING"}))
    final = wait_for_charge(client, "ch", interval=0.01, timeout=0.05)
    assert final.status is ChargeStatus.PENDING and not final.is_terminal
