# NBCpy

Python client for the NaanbuCoin Service API v0.3.0.

NBCpy is a small typed wrapper around the Service API. It is designed for web services,
browser games, Discord bots, desktop apps, CLI tools, and other integrations that need
payment, authorization, claim, payment allowance, subscription, user resolve,
maintenance status, and service-wallet operations.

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
- `POST /service/allowance-links` / `POST /service/allowance-callback-links`
- `POST /service/allowance-payments`
- `POST /service/subscription-links` / `POST /service/subscription-callback-links`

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

Check maintenance status before using the API (fail-closed):

```python
from nbcpy import NaanbuCoinClient

with NaanbuCoinClient.from_env() as client:
    if not client.is_available():
        # false = planned maintenance, no response = unreachable. Stop and show your own
        # message, e.g. "Upstream maintenance in progress".
        ...
```

`get_maintenance_status()` returns `True` (available) / `False` (maintenance) and raises when
the backend is unreachable, if you need to tell those cases apart. While NBC is under
maintenance every Service API call fails with `NaanbuCoinAPIError` where
`error.is_maintenance` is `True`.

Payment allowance: get the user's approval once, then charge without an approval screen:

```python
from nbcpy import NaanbuCoinAPIError, NaanbuCoinClient, new_idempotency_key

with NaanbuCoinClient.from_env() as client:
    link = client.create_allowance_link(
        amount=3000,
        valid_days=30,  # 1-30 days from approval
        memo="mini game play fee",
        idempotency_key=new_idempotency_key("allowance-link"),
    )
    # Show link["data"]["allowance_url"], poll get_allowance_link() until status == "approved",
    # then store data["allowance_id"] and data["user_id"].

    try:
        client.create_allowance_payment(
            allowance_id="<allowance_id>",
            user_id="<user_id>",
            amount=250,
            external_order_id="PLAY-20261028-0001",
            idempotency_key=new_idempotency_key("allowance-payment"),
        )
    except NaanbuCoinAPIError as error:
        if error.reauthorization_required:
            # ALLOWANCE_INSUFFICIENT / ALLOWANCE_EXPIRED / ALLOWANCE_REVOKED:
            # ask the user to approve a new allowance link.
            ...
        raise
```

Subscription: NBC manages renewals, cancellation, and expiry. Check `active` before granting
access:

```python
from nbcpy import NaanbuCoinClient, new_idempotency_key

with NaanbuCoinClient.from_env() as client:
    link = client.create_subscription_link(
        external_plan_id="premium-30d-v1",  # per plan, NOT per order
        external_order_id="SUB-20261028-0001",
        plan_name="Premium (30 days)",
        period_days=30,
        initial_amount=100,
        renewal_amount=300,
        idempotency_key=new_idempotency_key("subscription-link"),
    )
    # After approval:
    status = client.get_subscription_status(
        user_id="<user_id>", external_plan_id="premium-30d-v1"
    )
    if status["data"]["active"]:
        ...
```

`external_plan_id` identifies a plan, not an order. The amounts (`period_days`,
`initial_amount`, `renewal_amount`) are fixed per `external_plan_id`; to change them, use a
new `external_plan_id` (users must approve it again). Cancellation is only possible on the
NBC side; canceled subscriptions stay `active` until the paid period ends.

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
- Users linked as sub-accounts are resolved to their main NBC account by the API; store the
  `user_id` returned by NBC rather than assuming it maps 1:1 to a Discord account.
- Treat unknown fields as forward-compatible additions.
- Treat unknown statuses as non-terminal unless your service policy says otherwise.

## License

MIT
