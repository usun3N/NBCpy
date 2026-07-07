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
