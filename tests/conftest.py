import json
from collections.abc import Callable

import httpx
import pytest

from mulla import AuthenticatedClient

BASE_URL = "https://mulla.test"


class Recorder:
    """A MockTransport that records requests and answers from a handler"""

    def __init__(self, handler: Callable[[httpx.Request], httpx.Response]):
        self.handler = handler
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self.handler(request)

    @property
    def last(self) -> httpx.Request:
        return self.requests[-1]

    def last_json(self):
        return json.loads(self.last.content)


@pytest.fixture
def make_client():
    """Build an AuthenticatedClient whose sync and async transports answer from ``handler``"""

    def factory(handler, **kwargs):
        recorder = Recorder(handler)
        client = AuthenticatedClient(base_url=BASE_URL, api_secret="sk_test_456", **kwargs)
        client.set_httpx_client(
            httpx.Client(base_url=BASE_URL, headers=client._all_headers(), transport=httpx.MockTransport(recorder))
        )
        client.set_async_httpx_client(
            httpx.AsyncClient(base_url=BASE_URL, headers=client._all_headers(), transport=httpx.MockTransport(recorder))
        )
        return client, recorder

    return factory


def json_response(status: int, body) -> httpx.Response:
    return httpx.Response(status, json=body)
