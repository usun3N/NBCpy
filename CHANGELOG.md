# Changelog

## 0.2.0

- Support NaanbuCoin Service API v0.3.0.
- Added payment allowance helpers: allowance-link, allowance-callback-link, allowance lookup,
  and immediate allowance payments.
- Added subscription helpers: subscription-link, subscription-callback-link, status lookup,
  and subscription lookup.
- Added `get_maintenance_status()` and fail-closed `is_available()`.
- `NaanbuCoinAPIError` now parses the API's `{"error": {...}}` body and exposes `code`,
  `details`, `is_maintenance`, and `reauthorization_required`.

## 0.1.0

- Initial public-ready client for NaanbuCoin Service API v0.2.0.
- Added link, callback-link, user resolve, payment intent, transfer, and payment request helpers.
- Added explicit idempotency-key handling for endpoints that require it.
