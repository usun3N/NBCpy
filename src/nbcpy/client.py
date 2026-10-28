from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

import httpx

from nbcpy.errors import NaanbuCoinAPIError

DEFAULT_BASE_URL = "https://usun3n.net/NaanbuCoin/api/v1"

JsonDict = dict[str, Any]


class NaanbuCoinClient:
    """Synchronous client for the NaanbuCoin Service API."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | httpx.Timeout = 10.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if not api_key:
            msg = "api_key is required"
            raise ValueError(msg)
        self._api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(timeout=timeout, transport=transport)

    @classmethod
    def from_env(
        cls,
        *,
        api_key_var: str = "NBC_SERVICE_API_KEY",
        base_url_var: str = "NBC_API_BASE_URL",
        timeout: float | httpx.Timeout = 10.0,
    ) -> NaanbuCoinClient:
        """Create a client from environment variables."""

        api_key = os.getenv(api_key_var)
        if not api_key:
            msg = f"{api_key_var} is not set"
            raise ValueError(msg)
        return cls(api_key, base_url=os.getenv(base_url_var, DEFAULT_BASE_URL), timeout=timeout)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> NaanbuCoinClient:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def get_balance(self) -> JsonDict:
        return self._request("GET", "/service/balance")

    def resolve_user_by_username(self, username: str) -> JsonDict:
        return self._request(
            "GET",
            "/service/users/resolve/by-username",
            params={"username": username},
        )

    def resolve_user_by_discord_id(self, discord_user_id: str) -> JsonDict:
        return self._request(
            "GET",
            "/service/users/resolve/by-discord-id",
            params={"discord_user_id": discord_user_id},
        )

    def create_payment_link(
        self,
        *,
        external_order_id: str,
        amount: int,
        memo: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/payment-links",
            json=self._payload(
                external_order_id=external_order_id,
                amount=amount,
                memo=memo,
                expires_at=expires_at,
            ),
        )

    def get_payment_link(self, payment_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/payment-links/{payment_link_id}")

    def create_payment_callback_link(
        self,
        *,
        external_order_id: str,
        amount: int,
        callback_url: str,
        state: str | None = None,
        memo: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/payment-callback-links",
            json=self._payload(
                external_order_id=external_order_id,
                amount=amount,
                memo=memo,
                expires_at=expires_at,
                callback_url=callback_url,
                state=state,
            ),
        )

    def get_payment_callback_link(self, payment_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/payment-callback-links/{payment_link_id}")

    def create_authorization_link(self, *, expires_at: str | None = None) -> JsonDict:
        return self._request(
            "POST",
            "/service/authorization-links",
            json=self._payload(expires_at=expires_at),
        )

    def get_authorization_link(self, authorization_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/authorization-links/{authorization_link_id}")

    def create_authorization_callback_link(
        self,
        *,
        callback_url: str,
        state: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/authorization-callback-links",
            json=self._payload(callback_url=callback_url, state=state, expires_at=expires_at),
        )

    def get_authorization_callback_link(self, authorization_link_id: str) -> JsonDict:
        return self._request(
            "GET",
            f"/service/authorization-callback-links/{authorization_link_id}",
        )

    def create_claim_link(
        self,
        *,
        external_claim_id: str,
        amount: int,
        memo: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/claim-links",
            json=self._payload(
                external_claim_id=external_claim_id,
                amount=amount,
                memo=memo,
                expires_at=expires_at,
            ),
        )

    def get_claim_link(self, claim_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/claim-links/{claim_link_id}")

    def create_claim_callback_link(
        self,
        *,
        external_claim_id: str,
        amount: int,
        callback_url: str,
        state: str | None = None,
        memo: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/claim-callback-links",
            json=self._payload(
                external_claim_id=external_claim_id,
                amount=amount,
                memo=memo,
                expires_at=expires_at,
                callback_url=callback_url,
                state=state,
            ),
        )

    def get_claim_callback_link(self, claim_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/claim-callback-links/{claim_link_id}")

    def create_payment_intent(
        self,
        *,
        payer_user_id: str,
        external_order_id: str,
        amount: int,
        idempotency_key: str,
        memo: str | None = None,
        expires_at: str | None = None,
        return_url: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/payment-intents",
            idempotency_key=idempotency_key,
            json=self._payload(
                payer_user_id=payer_user_id,
                external_order_id=external_order_id,
                amount=amount,
                memo=memo,
                expires_at=expires_at,
                return_url=return_url,
            ),
        )

    def get_payment_intent(self, intent_id: str) -> JsonDict:
        return self._request("GET", f"/service/payment-intents/{intent_id}")

    def cancel_payment_intent(self, intent_id: str) -> JsonDict:
        return self._request("POST", f"/service/payment-intents/{intent_id}/cancel")

    def create_transfer(
        self,
        *,
        to_user_id: str,
        amount: int,
        idempotency_key: str,
        memo: str | None = None,
        source_system: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/transfers",
            idempotency_key=idempotency_key,
            json=self._payload(
                to_user_id=to_user_id,
                amount=amount,
                memo=memo,
                source_system=source_system,
            ),
        )

    def create_payment_request(
        self,
        *,
        payer_user_id: str,
        external_order_id: str,
        amount: int,
        idempotency_key: str,
        memo: str | None = None,
        expires_at: str | None = None,
        return_url: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/payment-requests",
            idempotency_key=idempotency_key,
            json=self._payload(
                payer_user_id=payer_user_id,
                external_order_id=external_order_id,
                amount=amount,
                memo=memo,
                expires_at=expires_at,
                return_url=return_url,
            ),
        )

    def get_payment_request(self, request_id: str) -> JsonDict:
        return self._request("GET", f"/service/payment-requests/{request_id}")

    def cancel_payment_request(self, request_id: str) -> JsonDict:
        return self._request("POST", f"/service/payment-requests/{request_id}/cancel")

    # ------------------------------------------------------------------
    # Maintenance status (v0.3.0)
    # ------------------------------------------------------------------

    def get_maintenance_status(self) -> bool:
        """Return ``True`` when NaanbuCoin is available and ``False`` during maintenance.

        Raises ``httpx.HTTPError`` or ``NaanbuCoinAPIError`` when the backend is unreachable or
        answers with something other than a boolean. Use :meth:`is_available` for a fail-closed
        check.
        """

        response = self._client.request("GET", f"{self.base_url}/maintenance/status")
        try:
            body = response.json()
        except ValueError:
            body = None
        if response.is_error or not isinstance(body, bool):
            msg = f"unexpected maintenance status response (HTTP {response.status_code})"
            raise NaanbuCoinAPIError(
                msg,
                status_code=response.status_code,
                response=body if isinstance(body, dict) else None,
            )
        return body

    def is_available(self) -> bool:
        """Fail-closed availability check.

        ``True`` only when the maintenance status endpoint answers ``true``. Planned
        maintenance (``false``) and an unreachable backend both return ``False``; tell your
        users the upstream service is unavailable in your own words.
        """

        try:
            return self.get_maintenance_status()
        except (httpx.HTTPError, NaanbuCoinAPIError):
            return False

    # ------------------------------------------------------------------
    # Payment allowances (v0.3.0)
    # ------------------------------------------------------------------

    def create_allowance_link(
        self,
        *,
        amount: int,
        valid_days: int,
        idempotency_key: str,
        memo: str | None = None,
        external_order_id: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/allowance-links",
            idempotency_key=idempotency_key,
            json=self._payload(
                amount=amount,
                valid_days=valid_days,
                memo=memo,
                external_order_id=external_order_id,
                expires_at=expires_at,
            ),
        )

    def get_allowance_link(self, allowance_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/allowance-links/{allowance_link_id}")

    def create_allowance_callback_link(
        self,
        *,
        amount: int,
        valid_days: int,
        callback_url: str,
        idempotency_key: str,
        state: str | None = None,
        memo: str | None = None,
        external_order_id: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/allowance-callback-links",
            idempotency_key=idempotency_key,
            json=self._payload(
                amount=amount,
                valid_days=valid_days,
                memo=memo,
                external_order_id=external_order_id,
                expires_at=expires_at,
                callback_url=callback_url,
                state=state,
            ),
        )

    def get_allowance_callback_link(self, allowance_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/allowance-callback-links/{allowance_link_id}")

    def get_allowance(self, allowance_id: str) -> JsonDict:
        return self._request("GET", f"/service/allowances/{allowance_id}")

    def create_allowance_payment(
        self,
        *,
        allowance_id: str,
        user_id: str,
        amount: int,
        external_order_id: str,
        idempotency_key: str,
        memo: str | None = None,
    ) -> JsonDict:
        """Charge the user immediately within an approved allowance.

        When the allowance is exhausted, expired, or revoked the raised
        ``NaanbuCoinAPIError`` has ``reauthorization_required == True``.
        """

        return self._request(
            "POST",
            "/service/allowance-payments",
            idempotency_key=idempotency_key,
            json=self._payload(
                allowance_id=allowance_id,
                user_id=user_id,
                amount=amount,
                external_order_id=external_order_id,
                memo=memo,
            ),
        )

    # ------------------------------------------------------------------
    # Subscriptions (v0.3.0)
    # ------------------------------------------------------------------

    def create_subscription_link(
        self,
        *,
        external_plan_id: str,
        external_order_id: str,
        plan_name: str,
        period_days: int,
        initial_amount: int,
        renewal_amount: int,
        idempotency_key: str,
        expires_at: str | None = None,
    ) -> JsonDict:
        """Create a subscription link.

        ``external_plan_id`` identifies the plan, not the order. The amounts are fixed per
        ``external_plan_id``; use a new ``external_plan_id`` to change them.
        """

        return self._request(
            "POST",
            "/service/subscription-links",
            idempotency_key=idempotency_key,
            json=self._payload(
                external_plan_id=external_plan_id,
                external_order_id=external_order_id,
                plan_name=plan_name,
                period_days=period_days,
                initial_amount=initial_amount,
                renewal_amount=renewal_amount,
                expires_at=expires_at,
            ),
        )

    def get_subscription_link(self, subscription_link_id: str) -> JsonDict:
        return self._request("GET", f"/service/subscription-links/{subscription_link_id}")

    def create_subscription_callback_link(
        self,
        *,
        external_plan_id: str,
        external_order_id: str,
        plan_name: str,
        period_days: int,
        initial_amount: int,
        renewal_amount: int,
        callback_url: str,
        idempotency_key: str,
        state: str | None = None,
        expires_at: str | None = None,
    ) -> JsonDict:
        return self._request(
            "POST",
            "/service/subscription-callback-links",
            idempotency_key=idempotency_key,
            json=self._payload(
                external_plan_id=external_plan_id,
                external_order_id=external_order_id,
                plan_name=plan_name,
                period_days=period_days,
                initial_amount=initial_amount,
                renewal_amount=renewal_amount,
                expires_at=expires_at,
                callback_url=callback_url,
                state=state,
            ),
        )

    def get_subscription_callback_link(self, subscription_link_id: str) -> JsonDict:
        return self._request(
            "GET",
            f"/service/subscription-callback-links/{subscription_link_id}",
        )

    def get_subscription_status(self, *, user_id: str, external_plan_id: str) -> JsonDict:
        """Return the subscription status; use ``data["active"]`` to decide access."""

        return self._request(
            "GET",
            "/service/subscriptions/status",
            params={"user_id": user_id, "external_plan_id": external_plan_id},
        )

    def get_subscription(self, subscription_id: str) -> JsonDict:
        return self._request("GET", f"/service/subscriptions/{subscription_id}")

    def _request(
        self,
        method: str,
        path: str,
        *,
        json: Mapping[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> JsonDict:
        headers = {"X-API-Key": self._api_key}
        if json is not None:
            headers["Content-Type"] = "application/json"
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key

        response = self._client.request(
            method,
            f"{self.base_url}{path}",
            headers=headers,
            json=json,
            params=params,
        )
        try:
            body = response.json()
        except ValueError:
            body = None

        if response.is_error:
            message = self._error_message(body) if isinstance(body, dict) else response.text
            raise NaanbuCoinAPIError(
                message or f"NaanbuCoin API returned HTTP {response.status_code}",
                status_code=response.status_code,
                response=body if isinstance(body, dict) else None,
            )

        if not isinstance(body, dict):
            msg = "NaanbuCoin API returned a non-JSON response"
            raise NaanbuCoinAPIError(msg, status_code=response.status_code)
        return body

    @staticmethod
    def _payload(**values: Any) -> JsonDict:
        return {key: value for key, value in values.items() if value is not None}

    @staticmethod
    def _error_message(body: Mapping[str, Any]) -> str:
        error = body.get("error")
        if isinstance(error, Mapping):
            message = error.get("message")
            if isinstance(message, str):
                return message
        for key in ("message", "error", "detail"):
            value = body.get(key)
            if isinstance(value, str):
                return value
        return "NaanbuCoin API request failed"
