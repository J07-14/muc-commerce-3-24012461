"""第8天 Flask 强化项目测试 —— 验证关键路由和JSON接口。"""

import json
from pathlib import Path

import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


@pytest.fixture
def login_client(client):
    """返回已登录的测试客户端。"""
    client.post("/login", data={"username": "student", "password": "day07"})
    return client


class TestHealth:
    """/health 不需要登录，确认服务存活。"""

    def test_health_returns_200_and_json(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data is not None
        assert data["ok"] is True
        assert data["service"] == "day08-flask-upgrade"


class TestMetricsAPI:
    """测试 /api/metrics 接口。"""

    def test_metrics_requires_login(self, client):
        resp = client.get("/api/metrics")
        assert resp.status_code == 302  # 重定向到登录页

    def test_metrics_returns_four_cards(self, login_client):
        resp = login_client.get("/api/metrics")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data is not None
        assert data["ok"] is True
        metrics = data["metrics"]
        assert len(metrics) == 4
        labels = [m["label"] for m in metrics]
        assert "总用户数" in labels
        assert "流失用户" in labels
        assert "总体流失率" in labels
        assert "平均订单数" in labels
        for m in metrics:
            assert "label" in m
            assert "value" in m
            assert "note" in m


class TestCategoriesAPI:
    """测试 /api/categories 接口。"""

    def test_categories_requires_login(self, client):
        resp = client.get("/api/categories")
        assert resp.status_code == 302

    def test_categories_default_returns_all(self, login_client):
        resp = login_client.get("/api/categories")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["ok"] is True
        assert data["category"] == "全部"
        assert len(data["rows"]) == 5  # 5个品类

    def test_categories_filter_by_fashion(self, login_client):
        resp = login_client.get("/api/categories?category=Fashion")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["category"] == "Fashion"
        assert len(data["rows"]) == 1
        assert data["rows"][0]["偏好品类"] == "Fashion"


class TestAskAPI:
    """测试 /api/ask 问答接口。"""

    def test_ask_returns_json_when_logged_in(self, login_client):
        resp = login_client.post(
            "/api/ask",
            data=json.dumps({"question": "总用户数"}),
            content_type="application/json",
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["ok"] is True
        assert "answer" in data
