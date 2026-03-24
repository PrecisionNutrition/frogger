"""Tests for glassfrog.exceptions and glassfrog.client."""

import pytest
from pathlib import Path

from glassfrog.exceptions import (
    GlassFrogError,
    GlassFrogAuthError,
    GlassFrogNotFoundError,
    GlassFrogAPIError,
    DeleteRequiresForceError,
)
from glassfrog.client import GlassFrogClient


# ── Exception tests ──────────────────────────────────────────────


class TestExceptionHierarchy:
    def test_base_error_is_exception(self):
        err = GlassFrogError("boom")
        assert isinstance(err, Exception)
        assert str(err) == "boom"

    def test_auth_error_inherits_base(self):
        err = GlassFrogAuthError("unauthorized")
        assert isinstance(err, GlassFrogError)

    def test_not_found_error_inherits_base(self):
        err = GlassFrogNotFoundError("missing")
        assert isinstance(err, GlassFrogError)

    def test_api_error_has_status_and_body(self):
        err = GlassFrogAPIError(status_code=500, body={"error": "internal"})
        assert isinstance(err, GlassFrogError)
        assert err.status_code == 500
        assert err.body == {"error": "internal"}

    def test_api_error_str(self):
        err = GlassFrogAPIError(status_code=502, body="bad gateway")
        assert "502" in str(err)

    def test_delete_requires_force_error(self):
        err = DeleteRequiresForceError(resource_type="role", record={"id": 42})
        assert isinstance(err, GlassFrogError)
        assert err.resource_type == "role"
        assert err.record == {"id": 42}
        assert "--force" in str(err)


# ── Client construction tests ────────────────────────────────────


class TestClientConstruction:
    def test_create_with_api_key(self):
        client = GlassFrogClient(api_key="test-key")
        assert client.api_key == "test-key"
        assert client.base_url == "https://api.glassfrog.com/api/v3"
        assert client.timeout == 30.0

    def test_custom_base_url(self):
        client = GlassFrogClient(api_key="k", base_url="https://custom.api/v3")
        assert client.base_url == "https://custom.api/v3"

    def test_from_key_file(self, tmp_path):
        key_file = tmp_path / "api_key.txt"
        key_file.write_text("my-secret-key\n")
        client = GlassFrogClient.from_key_file(key_file)
        assert client.api_key == "my-secret-key"

    def test_from_key_file_missing(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            GlassFrogClient.from_key_file(tmp_path / "nope.txt")


# ── Client HTTP tests ────────────────────────────────────────────


class TestClientHTTP:
    BASE = "https://api.glassfrog.com/api/v3"

    def test_auth_header_sent(self, httpx_mock):
        httpx_mock.add_response(url=f"{self.BASE}/circles", json={"circles": []})
        client = GlassFrogClient(api_key="tok123")
        client.get("/circles")
        req = httpx_mock.get_request()
        assert req.headers["X-Auth-Token"] == "tok123"

    def test_params_sent(self, httpx_mock):
        httpx_mock.add_response(json={"roles": []})
        client = GlassFrogClient(api_key="k")
        client.get("/roles", params={"circle_id": 5})
        req = httpx_mock.get_request()
        assert "circle_id=5" in str(req.url)

    def test_401_raises_auth_error(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/circles", status_code=401, json={"error": "unauth"}
        )
        client = GlassFrogClient(api_key="bad")
        with pytest.raises(GlassFrogAuthError):
            client.get("/circles")

    def test_403_raises_auth_error(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/circles", status_code=403, json={"error": "forbidden"}
        )
        client = GlassFrogClient(api_key="bad")
        with pytest.raises(GlassFrogAuthError):
            client.get("/circles")

    def test_404_raises_not_found_error(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/circles/999", status_code=404, json={"error": "missing"}
        )
        client = GlassFrogClient(api_key="k")
        with pytest.raises(GlassFrogNotFoundError):
            client.get("/circles/999")

    def test_500_raises_api_error(self, monkeypatch, httpx_mock):
        # Must return 500 for all 3 retry attempts
        for _ in range(3):
            httpx_mock.add_response(
                url=f"{self.BASE}/circles",
                status_code=500,
                json={"error": "server"},
            )
        # Eliminate sleep during retries
        monkeypatch.setattr("glassfrog.client.time.sleep", lambda _: None)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(GlassFrogAPIError) as exc_info:
            client.get("/circles")
        assert exc_info.value.status_code == 500

    def test_post_sends_json(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/roles",
            status_code=201,
            json={"roles": [{"id": 1}]},
        )
        client = GlassFrogClient(api_key="k")
        result = client.post("/roles", body={"name": "New Role"})
        req = httpx_mock.get_request()
        assert req.headers["content-type"] == "application/json"
        assert result == {"roles": [{"id": 1}]}

    def test_patch_sends_json(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/roles/1",
            status_code=200,
            json={"roles": [{"id": 1}]},
        )
        client = GlassFrogClient(api_key="k")
        result = client.patch("/roles/1", body={"name": "Updated"})
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        assert result == {"roles": [{"id": 1}]}

    def test_patch_returns_none_on_204(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/roles/1", status_code=204
        )
        client = GlassFrogClient(api_key="k")
        result = client.patch("/roles/1", body={"name": "Updated"})
        assert result is None

    def test_delete_works(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{self.BASE}/roles/1", status_code=204
        )
        client = GlassFrogClient(api_key="k")
        result = client.delete("/roles/1")
        req = httpx_mock.get_request()
        assert req.method == "DELETE"
        assert result is None
