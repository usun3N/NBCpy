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
