import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app, LoginIn, PositionIn


client = TestClient(app)


@pytest.fixture
def mock_redis():
    with patch("app.main.redis_client") as mock:
        mock.ping = AsyncMock()
        mock.hset = AsyncMock()
        mock.expire = AsyncMock()
        mock.hgetall = AsyncMock()
        yield mock


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_login_success(mock_redis):
    mock_redis.hset = AsyncMock()
    mock_redis.expire = AsyncMock()
    
    resp = client.post("/login", json={"user_id": "alice"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert resp.json()["user_id"] == "alice"


def test_login_no_redis():
    with patch("app.main.redis_client", None):
        resp = client.post("/login", json={"user_id": "alice"})
        assert resp.status_code == 503


def test_update_position_success(mock_redis):
    mock_redis.hset = AsyncMock()
    mock_redis.expire = AsyncMock()
    
    resp = client.post("/update_position", json={
        "user_id": "alice",
        "x": 1.0,
        "y": 2.0
    })
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_get_user_found(mock_redis):
    mock_redis.hgetall = AsyncMock(side_effect=[
        {"user_id": "alice", "last_seen": "123.45"},
        {"x": "1.0", "y": "2.0"}
    ])
    
    resp = client.get("/user/alice")
    assert resp.status_code == 200
    assert "user" in resp.json()
    assert "pos" in resp.json()


def test_get_user_not_found(mock_redis):
    mock_redis.hgetall = AsyncMock(side_effect=[{}, {}])
    
    resp = client.get("/user/alice")
    assert resp.status_code == 404
