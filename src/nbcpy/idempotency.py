from __future__ import annotations

from uuid import uuid4


def new_idempotency_key(prefix: str = "nbcpy") -> str:
    """Return a unique idempotency key for a new API operation.

    Reuse the returned value only when retrying the exact same operation.
    Generate a new value for a different payment intent, transfer, or payment request.
    """

    clean_prefix = prefix.strip().replace(" ", "-") or "nbcpy"
    return f"{clean_prefix}-{uuid4().hex}"
