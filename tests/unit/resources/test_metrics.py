"""Tests for glassfrog.resources.metrics."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import Metric
from glassfrog.resources.metrics import (
    create_metric,
    delete_metric,
    list_metrics,
    update_metric,
)

BASE = "https://api.glassfrog.com/api/v3"

METRIC_DATA = {
    "metrics": [
        {"id": 400, "description": "Revenue", "frequency": "Weekly", "global": True},
        {"id": 401, "description": "NPS", "frequency": "Monthly", "global": False},
    ]
}


class TestListMetrics:
    def test_returns_metric_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/metrics", json=METRIC_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_metrics(client)
        assert len(result) == 2
        assert all(isinstance(m, Metric) for m in result)
        assert result[0].description == "Revenue"
        assert result[0].is_global is True
        assert result[1].is_global is False

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=METRIC_DATA)
        client = GlassFrogClient(api_key="k")
        list_metrics(client, circle_id=1)
        req = httpx_mock.get_request()
        assert "circle_id=1" in str(req.url)


class TestCreateMetric:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "metrics": [
                {"id": 402, "description": "Velocity", "frequency": "Weekly", "global": False}
            ]
        }
        httpx_mock.add_response(url=f"{BASE}/metrics", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_metric(
            client,
            description="Velocity",
            frequency="Weekly",
            circle_id=1,
            role_id=10,
        )
        assert isinstance(result, Metric)
        assert result.id == 402
        assert result.is_global is False
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "metrics": [
                {
                    "description": "Velocity",
                    "frequency": "Weekly",
                    "circle_id": 1,
                    "role_id": 10,
                    "link": "",
                    "global": False,
                }
            ]
        }


class TestUpdateMetric:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/metrics/400", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_metric(client, 400, description="Updated Revenue")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"metrics": [{"description": "Updated Revenue"}]}


class TestDeleteMetric:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/metrics", json=METRIC_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_metric(client, 400)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/metrics", json=METRIC_DATA)
        httpx_mock.add_response(url=f"{BASE}/metrics/400", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_metric(client, 400, force=True)
        assert isinstance(result, Metric)
        assert result.id == 400
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/metrics", json=METRIC_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_metric(client, 400)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
