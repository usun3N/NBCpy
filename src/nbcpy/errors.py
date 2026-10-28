from __future__ import annotations

from typing import Any


class NaanbuCoinError(Exception):
    """Base exception for NBCpy."""


class NaanbuCoinAPIError(NaanbuCoinError):
    """Raised when the Service API returns an error response."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        response: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response = response

    @property
    def _error_body(self) -> dict[str, Any]:
        if self.response is None:
            return {}
        error = self.response.get("error")
        return error if isinstance(error, dict) else {}

    @property
    def code(self) -> str | None:
        """Error code such as ``ALLOWANCE_EXPIRED`` or ``MAINTENANCE``, if the API sent one."""

        code = self._error_body.get("code")
        return code if isinstance(code, str) else None

    @property
    def details(self) -> dict[str, Any]:
        details = self._error_body.get("details")
        return details if isinstance(details, dict) else {}

    @property
    def is_maintenance(self) -> bool:
        """True when NaanbuCoin rejected the request because it is under maintenance."""

        return self.status_code == 503 and self.code == "MAINTENANCE"

    @property
    def reauthorization_required(self) -> bool:
        """True when a payment allowance is exhausted, expired, or revoked.

        Ask the user to approve a new allowance (allowance-link / allowance-callback-link).
        """

        return self.details.get("reauthorization_required") is True
