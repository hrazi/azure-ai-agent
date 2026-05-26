import os
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def mock_settings(monkeypatch):
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://test.openai.azure.com/")
    monkeypatch.setenv("AZURE_OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
    monkeypatch.setenv("AZURE_OPENAI_API_VERSION", "2024-06-01")
    monkeypatch.setenv("API_KEY", "test-api-key")
    from src.config import get_settings
    get_settings.cache_clear()


@pytest.fixture
def client():
    from src.main import app
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_missing_api_key(client):
    response = client.post("/chat", json={"messages": [{"role": "user", "content": "hi"}]})
    assert response.status_code == 422  # missing required header


def test_chat_invalid_api_key(client):
    response = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "hi"}]},
        headers={"X-API-Key": "wrong-key"},
    )
    assert response.status_code == 401


@patch("src.api.routes.create_client")
@patch("src.api.routes.chat")
def test_chat_success(mock_chat, mock_create_client, client):
    mock_chat.return_value = "Hello! How can I help?"
    response = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "hi"}]},
        headers={"X-API-Key": "test-api-key"},
    )
    assert response.status_code == 200
    assert response.json() == {"reply": "Hello! How can I help?"}


@patch("src.api.routes.create_client")
@patch("src.api.routes.chat", side_effect=Exception("model not found"))
def test_chat_openai_error(mock_chat, mock_create_client, client):
    response = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "hi"}]},
        headers={"X-API-Key": "test-api-key"},
    )
    assert response.status_code == 502
