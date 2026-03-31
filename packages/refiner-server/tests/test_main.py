"""
Basic tests for AI Reiner Server
"""

import pytest
from fastapi.testclient import TestClient

from src.main import create_app
from src.models import CaptureRequest, DocumentType, CaptureSource, Message, Context


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(create_app())


@pytest.fixture
def sample_capture():
    """Sample capture request for testing."""
    return CaptureRequest(
        source=CaptureSource.VSCODE,
        messages=[
            Message(role="user", content="What's the difference between PostgreSQL and MySQL?"),
            Message(
                role="assistant",
                content="PostgreSQL and MySQL are both popular relational databases..."
            ),
        ],
        context=Context(
            workspace="test-project",
            active_file="app.py",
            git_branch="main",
        ),
        type=DocumentType.RESEARCH,
        topic="Database Comparison",
    )


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "AI Reiner Server"


def test_capture_conversation(client, sample_capture):
    """Test capturing a conversation."""
    response = client.post("/api/v1/capture", json=sample_capture.model_dump())
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["status"] == "pending"


def test_refine_conversation(client, sample_capture):
    """Test refining a conversation."""
    # First capture
    capture_response = client.post("/api/v1/capture", json=sample_capture.model_dump())
    capture_id = capture_response.json()["id"]

    # Then refine (with mock provider, should succeed)
    refine_request = {"capture_id": capture_id}
    refine_response = client.post("/api/v1/refine", json=refine_request)

    # With mock provider, should succeed
    assert refine_response.status_code == 200
    data = refine_response.json()
    assert "markdown_path" in data


def test_get_config(client):
    """Test getting configuration."""
    response = client.get("/api/v1/config")
    assert response.status_code == 200
    data = response.json()
    assert "config" in data
