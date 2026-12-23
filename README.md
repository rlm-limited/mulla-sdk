# mulla-sdk

Python client for the **Mulla payment gateway**. It charges MTN MoMo (`MTN_RW`) and Airtel Money (`AIRTEL_RW`)
wallets through one API. It's built the same way as our `airtel-momo` and `mtn-momo` SDKs (attrs models, httpx,
`sync` / `sync_detailed` / `asyncio` / `asyncio_detailed` per endpoint) so it can back an EVStation payment
plugin.

The API surface comes from [docs/mulla-gateway.postman_collection.json](docs/mulla-gateway.postman_collection.json).

## How it works

### A charge, end to end

The merchant's server never talks to MTN or Airtel directly. Mulla sends the USSD prompt and reports the outcome.
The result comes back by **webhook** (one URL per merchant) or by **polling** `GET /v1/charges/{id}`. Either way,
the status that counts is the one Mulla returns from the API.

```mermaid
sequenceDiagram
    autonumber
    participant App as EVStation / script
    participant SDK as mulla-sdk
    participant Mulla as Mulla gateway
    participant MNO as MTN / Airtel
    participant Phone as Payer's phone

    App->>SDK: phone "0788…", amount
    Note over SDK: normalize_msisdn → +250788…<br/>detect_provider → MTN_RW
    SDK->>Mulla: POST /v1/charges/initiate<br/>x-api-secret, x-idempotency-key = refid,<br/>x-device-id (UUID v4)
    Mulla-->>SDK: 201 Charge {id, reference, status: PENDING, expires_at}
    SDK-->>App: Charge (PENDING)
    Mulla->>MNO: request to pay (amount + fee)
    MNO->>Phone: USSD prompt "Pay 103 RWF?"
    Phone->>MNO: PIN (approve) or cancel
    MNO-->>Mulla: payment result

    alt Webhook (production)
        Mulla->>App: POST merchant webhook URL (/callback/mulla)
        App->>SDK: WebhookHandler.handle(body, headers)
        SDK->>Mulla: GET /v1/charges/{id} (confirm_charge)
        Mulla-->>SDK: Charge {status: SUCCESSFUL | FAILED}
        SDK-->>App: on_event(charge)
        App-->>Mulla: 200 {"status": "ok"}
    else Polling (scripts, fallback)
        loop every MULLA_POLL_INTERVAL until terminal or timeout
            SDK->>Mulla: GET /v1/charges/{id} (wait_for_charge)
            Mulla-->>SDK: Charge {status}
        end
        SDK-->>App: final Charge
    end
```

### Charge lifecycle

```mermaid
stateDiagram-v2
    [*] --> PENDING: initiate_charge / pay_checkout
    PENDING --> SUCCESSFUL: payer approves with PIN
    PENDING --> FAILED: payer cancels, low balance, provider error<br/>(failure_code, failure_message)
    PENDING --> EXPIRED: no answer by expires_at<br/>(10 min after creation)
    SUCCESSFUL --> [*]
    FAILED --> [*]
    EXPIRED --> [*]
```

`Charge.is_terminal` is true for anything but `PENDING`, and `Charge.is_successful` only for `SUCCESSFUL`. The payer
is charged `net_amount` (`amount` + `fee_amount`; 100 RWF came to 103 RWF in testing).

### EVStation top-up (planned `external/payments/mulla` plugin)

This mirrors the MTN MoMo plugin. MTN takes a callback URL per request; Mulla's webhook URL is fixed, so the session
context is kept server-side, keyed by charge id. `scripts/e2e_topup.py` runs these steps against the live gateway.

```mermaid
flowchart TD
    A([User requests top-up:<br/>msisdn, amount, session_id, otp]) --> B[TopUpModel.create_from_msisdn<br/>refid = uuid4]
    B --> C[detect_provider msisdn<br/>078/079 → MTN_RW · 072/073 → AIRTEL_RW]
    C --> D[initiate_charge<br/>idempotency_key = refid<br/>metadata = refid, session_id]
    D -->|MullaAPIError| E[TopUp failed<br/>HTTP 500 to client]
    D -->|PENDING| F[cache mulla_charge_id →<br/>refid, session_id, otp]
    F --> G{{Webhook arrives at<br/>/callback/mulla}}
    G --> H[parse_webhook → confirm_charge<br/>GET /v1/charges/id]
    H --> I{status}
    I -->|SUCCESSFUL| J[topup.update success=True<br/>credit_balance_to_tag]
    I -->|FAILED / EXPIRED| K[topup.update success=False]
    I -->|PENDING| L[ignore, wait for next event]
    J --> M{session_id and otp<br/>in cached context?}
    M -->|yes| N[start_session_with_topup_callback<br/>start charging]
    M -->|no| O([Balance credited])
```

### Gateway rules confirmed against the live API

| Rule | What happens otherwise |
|---|---|
| Base URL is `https://core.mulla.app/gateway` | nginx `404 Not Found` (HTML) |
| Send exactly one credential: API key in `x-api-secret` **or** a JWT in `Authorization: Bearer` | `400 AUTH_CREDENTIALS_AMBIGUOUS` |
| `phone_number` in E.164 with `+` (`+2507…`) | `400 Invalid Phone Number` |
| `x-device-id` is a UUID v4 (the SDK derives a stable one from the hostname) | `400 Device ID must be a valid UUID v4` |
| `x-platform` header present (`server` is accepted) | `400 Platform is required for security` |
| `amount` ≥ 10 | `400 amount must not be less than 10` |

## Installation

```bash
pip install "mulla-sdk @ git+https://github.com/rlm-limited/mulla-sdk.git"
# or, in a uv project
uv add "mulla-sdk @ git+https://github.com/rlm-limited/mulla-sdk.git" --tag v0.1.0
```

## Usage

```python
from mulla import AuthenticatedClient, detect_provider, normalize_msisdn, wait_for_charge
from mulla.api.charges import initiate_charge
from mulla.models import InitiateChargeBody

client = AuthenticatedClient(
    base_url="https://core.mulla.app/gateway",
    api_secret="sk_live_...",  # merchant API key, sent as x-api-secret
)
# or: AuthenticatedClient.from_env()  - reads MULLA_BASE_URL and MULLA_API_SECRET

msisdn = normalize_msisdn("0788123456")  # -> "+250788123456"
charge = initiate_charge.sync(
    client=client,
    body=InitiateChargeBody(
        provider=detect_provider(msisdn),  # 078/079 -> MTN_RW, 072/073 -> AIRTEL_RW
        amount=1000,
        phone_number=msisdn,
        reason="EV top-up",
        metadata={"refid": "topup-123"},
    ),
    idempotency_key="topup-123",  # x-idempotency-key: retries cannot double-charge
)
print(charge.id, charge.status)  # ... PENDING - the payer gets a USSD prompt

final = wait_for_charge(client, charge.id, timeout=180)  # or wait for the webhook
print(final.status, final.is_successful)
```

* **Authentication: exactly one credential.** Use the merchant API key (`sk_live_...`) as `api_secret`; it is
  sent as `x-api-secret`. Pass `token=` instead only for a dashboard JWT (`Authorization: Bearer`). Mulla answers
  `400 AUTH_CREDENTIALS_AMBIGUOUS` to a request carrying both, so the client refuses to be built with both. The
  Postman collection shows both headers, but in practice only one is ever filled in.
* `sync()` / `asyncio()` return the parsed model and raise `mulla.MullaAPIError` on a non-2xx answer.
* `sync_detailed()` / `asyncio_detailed()` return a `Response` with `status_code`, `content`, `headers`, `parsed`
  and `error`, and never raise for API errors.

### Endpoints (v1: payments subset)

| Module | Endpoint |
|---|---|
| `mulla.api.charges.initiate_charge` | `POST /v1/charges/initiate` - direct charge (USSD push) |
| `mulla.api.charges.get_charge` | `GET /v1/charges/{id}` |
| `mulla.api.charges.list_charges` | `GET /v1/charges` |
| `mulla.api.checkout.initiate_checkout` | `POST /v1/charges/checkout` - hosted checkout |
| `mulla.api.checkout.get_checkout` / `pay_checkout` | `GET /v1/checkout/{id}`, `POST /v1/checkout/{id}/pay` |
| `mulla.api.webhooks.*` | create / get / update / test / rotate-secret on `/v1/webhooks` |
| `mulla.api.customers.*` | create / list / get / update on `/v1/customers` |
| `mulla.api.misc.list_currencies` / `list_countries` | reference data |

Merchants, teams, invoices, payouts, recharge, logs and API-key management are in the collection but not in v1.

### Webhooks

Mulla posts results to **one webhook URL per merchant**, registered with `create_webhook`. MTN MoMo takes a
callback URL per request; Mulla doesn't, so request context such as a session id or OTP can't go in the query
string. Put your reference in `metadata` and keep a `charge id -> context` map on your side.

```python
from mulla import WebhookHandler, confirm_charge


def on_event(event):
    charge = confirm_charge(client, event)  # re-fetch from Mulla: the payload is not trusted
    if charge.is_successful:
        ...
    elif charge.is_terminal:
        ...


handler = WebhookHandler(on_event)


# FastAPI
@app.post("/callback/mulla")
async def mulla_webhook(request: Request):
    result = await handler.ahandle(await request.body(), request.headers)
    return JSONResponse(result.body, status_code=result.status_code)
```

Mulla doesn't document the webhook payload or how it is signed. Until it does, confirm every event with
`confirm_charge`. Once the signature header is known, pass `verify=hmac_sha256_verifier(secret, header_name=...)`.
`scripts/webhook_listener.py` shows you the real payload and headers.

## Manual testing with the standalone scripts

```bash
uv sync
cp .env.example .env          # fill in MULLA_API_SECRET (sk_live_...) and MULLA_TEST_PHONE

uv run python scripts/check_auth.py                            # read-only: are the credentials accepted?
uv run python scripts/initiate_charge.py --amount 100 --wait   # USSD push to MULLA_TEST_PHONE, wait for result
uv run python scripts/get_charge.py <charge_id>
uv run python scripts/list_charges.py --status PENDING --limit 5
uv run python scripts/checkout.py --amount 100 [--pay --phone 0788123456 --wait]
uv run python scripts/e2e_topup.py --phone 0788123456 --amount 100   # the EVStation top-up flow, step by step
```

Every script accepts `--raw` to print the full response body. **Charges move real money** on a live account.

### Finding out what the webhook really sends

```bash
uv run python scripts/webhook_listener.py                      # terminal 1: listens on :8787
cloudflared tunnel --url http://localhost:8787                 # terminal 2 (or: ngrok http 8787)
uv run python scripts/webhook.py create --url https://<tunnel-host>/callback/mulla
uv run python scripts/webhook.py test                          # or make a real charge
```

The listener prints every header and the body, tests signature-like headers against `MULLA_WEBHOOK_SECRET`, and
re-fetches the charge. It saves each delivery under `captures/` (git-ignored; real payment data, so sanitize it
before making fixtures from it).

## Development

```bash
uv sync
uv run pytest                 # offline tests; live tests skip unless .env has credentials
uv run ruff check . && uv run ruff format --check .
```

Live tests (`tests/test_live.py`) need `MULLA_BASE_URL` and `MULLA_API_SECRET`. The live charge test also needs
`MULLA_TEST_PHONE` and `MULLA_LIVE_CHARGE=1`.

## What the collection doesn't tell us yet

* **Response shapes.** None of the saved Postman examples has a response body. `Charge` and the list envelope
  (`{data: [...], total, page, limit, total_pages}`) now match the live gateway (see
  `tests/test_charge_live_shape.py`). `Checkout`, `WebhookConfig` and `Customer` are still lenient guesses that keep
  unknown keys in `additional_properties` and `raw`.
* **Webhook payload and signature.** See above.
* **Sandbox.** Only the live gateway has been tested; a sandbox URL hasn't been confirmed.
* **Device headers.** The SDK sends the ten `x-*` device headers from the collection with server defaults. Override
  them with `headers=` or `MULLA_HEADER_*`.
