"""GlassFrog API v3 HTTP client with retry logic."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import httpx

from glassfrog.exceptions import (
    GlassFrogAPIError,
    GlassFrogAuthError,
    GlassFrogNotFoundError,
)

_DEFAULT_BASE_URL = "https://api.glassfrog.com/api/v3"
_DEFAULT_KEY_PATH = Path.home() / ".config" / "glassfrog" / "api_key.txt"
_MAX_ATTEMPTS = 3
_BACKOFF_SECONDS = (1.0, 2.0, 4.0)
_RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})


class GlassFrogClient:
    """Immutable HTTP client for the GlassFrog API v3.

    Attributes are set once at construction and never mutated.
    """

    __slots__ = ("_api_key", "_base_url", "_timeout", "_http")

    def __init__(
        self,
        api_key: str,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ) -> None:
        object.__setattr__(self, "_api_key", api_key)
        object.__setattr__(self, "_base_url", base_url.rstrip("/"))
        object.__setattr__(self, "_timeout", timeout)
        object.__setattr__(
            self,
            "_http",
            httpx.Client(
                base_url=self._base_url,
                headers={"X-Auth-Token": api_key},
                timeout=timeout,
            ),
        )

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("GlassFrogClient is immutable")

    # ── Public properties ────────────────────────────────────────

    @property
    def api_key(self) -> str:
        return self._api_key

    @property
    def base_url(self) -> str:
        return self._base_url

    @property
    def timeout(self) -> float:
        return self._timeout

    # ── Lifecycle ──────────────────────────────────────────────────

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http.close()

    def __enter__(self) -> GlassFrogClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    # ── Construction helpers ─────────────────────────────────────

    @classmethod
    def from_key_file(
        cls,
        path: Path = _DEFAULT_KEY_PATH,
        **kwargs: Any,
    ) -> GlassFrogClient:
        """Create a client using an API key stored in a text file."""
        key = Path(path).read_text().strip()
        return cls(api_key=key, **kwargs)

    # ── HTTP methods ─────────────────────────────────────────────

    def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send a GET request and return the parsed JSON response."""
        response = self._request("GET", path, params=params)
        return response.json()

    def post(
        self,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send a POST request with a JSON body."""
        response = self._request("POST", path, json=body)
        return response.json()

    def patch(
        self,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """Send a PATCH request. Returns parsed JSON or None on 204."""
        response = self._request("PATCH", path, json=body)
        if response.status_code == 204:
            return None
        return response.json()

    def delete(self, path: str) -> None:
        """Send a DELETE request."""
        self._request("DELETE", path)

    # ── Internal ─────────────────────────────────────────────────

    def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        """Execute an HTTP request with retry and error mapping."""
        last_response: httpx.Response | None = None

        for attempt in range(_MAX_ATTEMPTS):
            response = self._http.request(method, path, **kwargs)
            last_response = response

            if response.status_code < 400:
                return response

            # Non-retryable errors: raise immediately
            if response.status_code not in _RETRYABLE_STATUS:
                self._raise_for_status(response)

            # Retryable: back off unless this is the last attempt
            if attempt < _MAX_ATTEMPTS - 1:
                time.sleep(_BACKOFF_SECONDS[attempt])

        # All retries exhausted
        assert last_response is not None
        self._raise_for_status(last_response)
        # unreachable, but keeps mypy happy
        raise AssertionError  # pragma: no cover

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        """Map HTTP status codes to SDK exceptions."""
        status = response.status_code
        try:
            body: object = response.json()
        except Exception:
            body = response.text

        if status in (401, 403):
            raise GlassFrogAuthError(f"{status}: {body}")
        if status == 404:
            raise GlassFrogNotFoundError(f"{status}: {body}")
        raise GlassFrogAPIError(status_code=status, body=body)
