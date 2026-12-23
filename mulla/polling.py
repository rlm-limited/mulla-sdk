"""Polling a charge until it settles - the fallback when the webhook is late or not set up"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable

from .api.charges import get_charge
from .client import AuthenticatedClient, Client
from .models.charge import Charge


def wait_for_charge(
    client: AuthenticatedClient | Client,
    charge_id: str,
    *,
    interval: float = 5.0,
    timeout: float = 180.0,
    on_poll: Callable[[Charge], None] | None = None,
) -> Charge:
    """Poll ``GET /v1/charges/{id}`` until the charge is no longer PENDING, or until ``timeout``

    Args:
        client: An AuthenticatedClient.
        charge_id: The charge to watch.
        interval: Seconds between polls.
        timeout: Give up after this many seconds and return the last state seen.
        on_poll: Called with every fetched Charge, e.g. to print progress.

    Returns:
        The last fetched Charge. Check ``charge.is_terminal`` - it is False if the timeout was hit.

    Raises:
        errors.MullaAPIError: If a poll gets a non-2xx answer.
    """
    deadline = time.monotonic() + timeout
    while True:
        charge = get_charge.sync(client=client, charge_id=charge_id) or Charge(id=charge_id)
        if on_poll is not None:
            on_poll(charge)
        if charge.is_terminal or time.monotonic() + interval > deadline:
            return charge
        time.sleep(interval)


async def await_charge(
    client: AuthenticatedClient | Client,
    charge_id: str,
    *,
    interval: float = 5.0,
    timeout: float = 180.0,
    on_poll: Callable[[Charge], None] | None = None,
) -> Charge:
    """Async version of wait_for_charge"""
    deadline = time.monotonic() + timeout
    while True:
        charge = await get_charge.asyncio(client=client, charge_id=charge_id) or Charge(id=charge_id)
        if on_poll is not None:
            on_poll(charge)
        if charge.is_terminal or time.monotonic() + interval > deadline:
            return charge
        await asyncio.sleep(interval)


__all__ = ["await_charge", "wait_for_charge"]
