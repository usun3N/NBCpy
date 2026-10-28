from __future__ import annotations

import json
from typing import Any

import httpx
import pytest

from nbcpy import NaanbuCoinAPIError, NaanbuCoinClient, new_idempotency_key


def make_client(handler: httpx.MockTransport) -> NaanbuCoinClient:
    return NaanbuCoinClient("test-key", base_url="https://example.test/api/v1", transport=handler)


def json_response(data: dict[str, Any], status_code: int = 200) -> httpx.Response:
    return httpx.Response(status_code, json=data)


def test_resolve_user_by_discord_id_sets_api_key_and_query() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/api/v1/service/users/resolve/by-discord-id"
        assert request.url.params["discord_user_id"] == "423662596533518358"
        assert request.headers["X-API-Key"] == "test-key"
        return json_response({"data": {"username": "usun3n"}})

    with make_client(httpx.MockTransport(handler)) as client:
        result = client.resolve_user_by_discord_id("423662596533518358")

    assert result["data"]["username"] == "usun3n"


def test_create_payment_callback_link_omits_none_values() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body == {
            "external_order_id": "ORDER-1",
            "amount": 1,
            "callback_url": "https://example.com/callback",
            "state": "state-1",
        }
        return json_response({"data": {"payment_link_id": "plink_1", "status": "pending"}}, 201)

    with make_client(httpx.MockTransport(handler)) as client:
        result = client.create_payment_callback_link(
            external_order_id="ORDER-1",
            amount=1,
            callback_url="https://example.com/callback",
            state="state-1",
        )

    assert result["data"]["payment_link_id"] == "plink_1"


def test_create_payment_intent_sends_idempotency_key() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Idempotency-Key"] == "payment-intent-key-1"
        body = json.loads(request.content)
        assert body["payer_user_id"] == "user-1"
        assert body["external_order_id"] == "ORDER-1"
        return json_response({"data": {"intent_id": "intent_1", "status": "pending"}}, 201)

    with make_client(httpx.MockTransport(handler)) as client:
        result = client.create_payment_intent(
            payer_user_id="user-1",
            external_order_id="ORDER-1",
            amount=1,
            idempotency_key="payment-intent-key-1",
        )

    assert result["data"]["intent_id"] == "intent_1"


def test_api_error_includes_status_code_and_response() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return json_response({"message": "not found"}, 404)

    with (
        make_client(httpx.MockTransport(handler)) as client,
        pytest.raises(NaanbuCoinAPIError) as exc_info,
    ):
        client.get_payment_link("missing")

    assert exc_info.value.status_code == 404
    assert exc_info.value.response == {"message": "not found"}
    assert str(exc_info.value) == "not found"


def test_new_idempotency_key_has_prefix_and_is_unique() -> None:
    first = new_idempotency_key("payment-intent")
    second = new_idempotency_key("payment-intent")

    assert first.startswith("payment-intent-")
    assert second.startswith("payment-intent-")
    assert first != second


def test_nested_error_body_sets_code_and_reauthorization_flag() -> None:
    error_body = {
        "error": {
            "code": "ALLOWANCE_EXPIRED",
            "message": "allowance has expired",
            "details": {"reauthorization_required": True, "allowance_id": "alw_1"},
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/service/allowance-payments"
        assert request.headers["Idempotency-Key"] == "pay-key-1"
        assert json.loads(request.content) == {
            "allowance_id": "alw_1",
            "user_id": "user-1",
            "amount": 10,
            "external_order_id": "ORDER-1",
        }
        return json_response(error_body, 422)

    with (
        make_client(httpx.MockTransport(handler)) as client,
        pytest.raises(NaanbuCoinAPIError) as exc_info,
    ):
        client.create_allowance_payment(
            allowance_id="alw_1",
            user_id="user-1",
            amount=10,
            external_order_id="ORDER-1",
            idempotency_key="pay-key-1",
        )

    error = exc_info.value
    assert str(error) == "allowance has expired"
    assert error.code == "ALLOWANCE_EXPIRED"
    assert error.reauthorization_required is True
    assert error.is_maintenance is False


def test_maintenance_error_is_detected() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return json_response({"error": {"code": "MAINTENANCE", "message": "maintenance"}}, 503)

    with (
        make_client(httpx.MockTransport(handler)) as client,
        pytest.raises(NaanbuCoinAPIError) as exc_info,
    ):
        client.get_balance()

    assert exc_info.value.is_maintenance is True


@pytest.mark.parametrize(("payload", "expected"), [(True, True), (False, False)])
def test_maintenance_status_returns_boolean(payload: bool, expected: bool) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/maintenance/status"
        return httpx.Response(200, json=payload)

    with make_client(httpx.MockTransport(handler)) as client:
        assert client.get_maintenance_status() is expected
        assert client.is_available() is expected


def test_is_available_fails_closed_when_unreachable() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("unreachable", request=request)

    with make_client(httpx.MockTransport(handler)) as client:
        assert client.is_available() is False
        with pytest.raises(httpx.ConnectError):
            client.get_maintenance_status()


def test_create_allowance_callback_link_sends_body_and_idempotency_key() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/service/allowance-callback-links"
        assert request.headers["Idempotency-Key"] == "allowance-key-1"
        assert json.loads(request.content) == {
            "amount": 3000,
            "valid_days": 30,
            "callback_url": "https://example.com/callback",
            "state": "state-1",
        }
        return json_response({"data": {"allowance_link_id": "alink_1", "status": "pending"}}, 201)

    with make_client(httpx.MockTransport(handler)) as client:
        result = client.create_allowance_callback_link(
            amount=3000,
            valid_days=30,
            callback_url="https://example.com/callback",
            state="state-1",
            idempotency_key="allowance-key-1",
        )

    assert result["data"]["allowance_link_id"] == "alink_1"


def test_create_subscription_link_and_status() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            assert request.url.path == "/api/v1/service/subscription-links"
            assert request.headers["Idempotency-Key"] == "sub-key-1"
            assert json.loads(request.content) == {
                "external_plan_id": "premium-30d-v1",
                "external_order_id": "SUB-1",
                "plan_name": "Premium",
                "period_days": 30,
                "initial_amount": 100,
                "renewal_amount": 300,
            }
            return json_response({"data": {"subscription_link_id": "slink_1"}}, 201)
        assert request.url.path == "/api/v1/service/subscriptions/status"
        assert request.url.params["user_id"] == "user-1"
        assert request.url.params["external_plan_id"] == "premium-30d-v1"
        return json_response({"data": {"active": True, "remaining_days": 12}})

    with make_client(httpx.MockTransport(handler)) as client:
        link = client.create_subscription_link(
            external_plan_id="premium-30d-v1",
            external_order_id="SUB-1",
            plan_name="Premium",
            period_days=30,
            initial_amount=100,
            renewal_amount=300,
            idempotency_key="sub-key-1",
        )
        status = client.get_subscription_status(user_id="user-1", external_plan_id="premium-30d-v1")

    assert link["data"]["subscription_link_id"] == "slink_1"
    assert status["data"]["active"] is True
