# NBCpy

Python client for the NaanbuCoin Service API v0.2.0.

NBCpy is a small typed wrapper around the Service API. It is designed for web services,
browser games, Discord bots, desktop apps, CLI tools, and other integrations that need
payment, authorization, claim, user resolve, and service-wallet operations.

## Installation

NBCpy is not published to PyPI yet. Install it directly from GitHub:

```bash
pip install git+https://github.com/usun3N/NBCpy.git
```

To pin the current main branch:

```bash
pip install "nbcpy @ git+https://github.com/usun3N/NBCpy.git@main"
```

For local development:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

## API Key

Set the API key in an environment variable. Do not commit real API keys.

```powershell
$env:NBC_SERVICE_API_KEY = "nbc_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

```python
from nbcpy import NaanbuCoinClient

with NaanbuCoinClient.from_env() as client:
    user = client.resolve_user_by_discord_id("423662596533518358")
    print(user["data"]["username"])
```

## Flow Selection

Choose the integration flow based on the app shape:

| App shape | Recommended flow |
| --- | --- |
| Web service, SPA, browser game | `*-callback-link` |
| Discord bot, desktop app, CLI, native game client | `*-link` + polling |

For web services and browser games, callback links let the user return to your app after
the NBC action, avoiding extra completion tabs or detached wait screens.

For Discord bots and desktop apps, generate a link, show it to the user, then poll the
status endpoint until the operation completes, is rejected, expires, or is canceled.

Callback query parameters are only a notification and return path. Always re-fetch the
status endpoint before marking payment, authorization, or claim as complete.

## Idempotency Warning

`Idempotency-Key` is required for:

- `POST /service/payment-intents`
- `POST /service/transfers`
- `POST /service/payment-requests`

Use the same idempotency key only when retrying the exact same operation. Generate a new
key for a different payment intent, transfer, or payment request.

If you reuse the same `Idempotency-Key` for a different operation, the API can return the
first resource created with that key. That can make a new order appear stuck on an older
`pending` resource.

```python
from nbcpy import NaanbuCoinClient, new_idempotency_key

with NaanbuCoinClient.from_env() as client:
    result = client.create_payment_intent(
        payer_user_id="59688e0e-c1ae-4109-acb7-97b0f98e0ed6",
        external_order_id="ORDER-20260707-0001",
        amount=1,
        idempotency_key=new_idempotency_key("payment-intent"),
        memo="test payment intent",
        return_url="https://example.com/payment/complete",
    )
```

`external_order_id`, `external_claim_id`, and callback `state` should also be unique for
their own purpose:

- `external_order_id`: unique per order/payment operation in your service
- `external_claim_id`: unique per claim operation in your service
- `state`: hard-to-guess value used to match callback responses to your session/order

## Examples

Create a payment callback link for a web service or browser game:

```python
from nbcpy import NaanbuCoinClient

with NaanbuCoinClient.from_env() as client:
    link = client.create_payment_callback_link(
        external_order_id="ORDER-20260707-0002",
        amount=1,
        callback_url="https://example.com/naanbucoin/payment/callback",
        state="session-random-value",
        memo="browser game item",
    )

payment_url = link["data"]["payment_url"]
```

Create a payment link for a Discord bot or desktop app:

```python
from nbcpy import NaanbuCoinClient

with NaanbuCoinClient.from_env() as client:
    link = client.create_payment_link(
        external_order_id="ORDER-20260707-0003",
        amount=1,
        memo="discord bot purchase",
    )
    payment_link_id = link["data"]["payment_link_id"]
    payment_url = link["data"]["payment_url"]

    # Send payment_url to the user, then poll:
    status = client.get_payment_link(payment_link_id)
```

Resolve a user by Discord ID:

```python
from nbcpy import NaanbuCoinClient

with NaanbuCoinClient.from_env() as client:
    user = client.resolve_user_by_discord_id("423662596533518358")
```

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
python -m mypy
python -m build
python -m twine check dist/*
```

## Security Notes

- Never expose the service API key in browser JavaScript.
- Do not log API keys, tokens, payment URLs, claim URLs, or callback URLs containing state.
- Store `transaction_id` and prevent double application of completed payment/claim results.
- Treat unknown fields as forward-compatible additions.
- Treat unknown statuses as non-terminal unless your service policy says otherwise.

## License

MIT
