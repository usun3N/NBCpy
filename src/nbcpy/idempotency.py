from __future__ import annotations

from uuid import uuid4


def new_idempotency_key(prefix: str = "nbcpy") -> str:
    """Return a unique idempotency key for a new API operation.

    Reuse the returned value only when retrying the exact same operation.
    Generate a new value for a different operation (payment intent, transfer, payment request,
    allowance link, allowance payment, subscription link, ...).
    """

    clean_prefix = prefix.strip().replace(" ", "-") or "nbcpy"
    return f"{clean_prefix}-{uuid4().hex}"
