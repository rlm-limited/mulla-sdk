from mulla import Provider
from mulla.api.checkout import get_checkout, initiate_checkout, pay_checkout
from mulla.api.customers import create_customer, list_customers, update_customer
from mulla.api.misc import list_countries, list_currencies
from mulla.api.webhooks import create_webhook, get_webhook, rotate_webhook_secret, test_webhook, update_webhook
from mulla.models import CheckoutBody, CustomerBody, PayCheckoutBody, WebhookConfigBody

from .conftest import json_response


def test_checkout_flow(make_client):
    def handler(request):
        if request.url.path == "/v1/charges/checkout":
            return json_response(200, {"data": {"id": "ch_c", "checkout_url": "https://pay.mulla/c/ch_c?token=tk_1"}})
        if request.url.path.endswith("/pay"):
            return json_response(200, {"data": {"id": "ch_c", "status": "PENDING"}})
        return json_response(200, {"data": {"id": "ch_c", "status": "PENDING"}})

    client, rec = make_client(handler)
    checkout = initiate_checkout.sync(
        client=client, body=CheckoutBody(amount=1000, success_url="https://s", cancel_url="https://c")
    )
    assert checkout.id == "ch_c"
    assert checkout.token == "tk_1"  # recovered from the URL query string
    assert rec.last.headers["x-idempotency-key"]

    get_checkout.sync(client=client, charge_id=checkout.id, token=checkout.token)
    assert rec.last.url.path == "/v1/checkout/ch_c"
    assert rec.last.url.params["token"] == "tk_1"

    charge = pay_checkout.sync(
        client=client,
        charge_id=checkout.id,
        token=checkout.token,
        body=PayCheckoutBody(provider=Provider.AIRTEL_RW, phone_number="250730000000"),
    )
    assert rec.last.url.path == "/v1/checkout/ch_c/pay"
    assert rec.last_json() == {"provider": "AIRTEL_RW", "phone_number": "250730000000"}
    assert charge.id == "ch_c"


def test_webhook_endpoints(make_client):
    client, rec = make_client(
        lambda r: json_response(200, {"data": {"id": "wh_1", "url": "https://x/cb", "is_active": True, "secret": "s"}})
    )

    cfg = create_webhook.sync(client=client, body=WebhookConfigBody(url="https://x/cb", is_active=True))
    assert (rec.last.method, rec.last.url.path) == ("POST", "/v1/webhooks")
    assert rec.last_json() == {"url": "https://x/cb", "is_active": True}
    assert cfg.secret == "s" and cfg.is_active is True

    update_webhook.sync(client=client, body=WebhookConfigBody(is_active=False))
    assert rec.last.method == "PATCH" and rec.last_json() == {"is_active": False}

    get_webhook.sync(client=client)
    assert rec.last.method == "GET"
    test_webhook.sync(client=client)
    assert rec.last.url.path == "/v1/webhooks/test"
    rotate_webhook_secret.sync(client=client)
    assert rec.last.url.path == "/v1/webhooks/rotate-secret"
    assert rec.last.headers["x-idempotency-key"]


def test_customer_endpoints(make_client):
    client, rec = make_client(lambda r: json_response(200, {"data": {"id": "cus_1", "full_name": "Jean"}}))

    customer = create_customer.sync(client=client, body=CustomerBody(full_name="Jean", phone="+250788111111"))
    assert customer.id == "cus_1" and customer.full_name == "Jean"
    assert rec.last_json() == {"full_name": "Jean", "phone": "+250788111111"}

    update_customer.sync(client=client, customer_id="cus_1", body=CustomerBody(city="Kigali"))
    assert rec.last.method == "PATCH" and rec.last_json() == {"city": "Kigali"}

    list_customers.sync(client=client, keyword="Jean", sort_field="name")
    assert dict(rec.last.url.params) == {"keyword": "Jean", "sortField": "name"}


def test_reference_data(make_client):
    client, rec = make_client(lambda r: json_response(200, {"data": [{"code": "RWF"}, {"code": "USD"}]}))
    page = list_currencies.sync(client=client, is_supported=True)
    assert rec.last.url.params["is_supported"] == "true"
    assert [c["code"] for c in page] == ["RWF", "USD"]

    list_countries.sync(client=client, iso="RW")
    assert rec.last.url.path == "/v1/countries" and rec.last.url.params["iso"] == "RW"
