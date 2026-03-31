"""
Tests for AI Reiner API Endpoints
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import create_app
from models import CaptureRequest, DocumentType, CaptureSource, Message, Context


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(create_app())


@pytest.fixture
def sample_capture():
    """Sample capture request for testing."""
    return CaptureRequest(
        id="test-api-capture-123",
        source=CaptureSource.CLI,
        messages=[
            Message(role="user", content="What is FastAPI?"),
            Message(
                role="assistant",
                content="FastAPI is a modern web framework for building APIs with Python..."
            ),
        ],
        context=Context(
            workspace="test-project",
            active_file="app.py",
            git_branch="main",
            language="python",
        ),
        type=DocumentType.RESEARCH,
        topic="FastAPI Framework Overview",
        tags=["api", "python", "web"],
        timestamp=1234567890.0,
    )


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data


    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "AI Reiner Server"


class TestCaptureEndpoints:
    """Tests for capture endpoints."""

    def test_capture_conversation(self, client, sample_capture):
        """Test capturing a conversation."""
        response = client.post("/api/v1/capture", json=sample_capture.model_dump())
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["status"] == "pending"
        assert data["id"] == sample_capture.id


    def test_capture_conversation_invalid_data(self, client):
        """Test capturing with invalid data."""
        response = client.post("/api/v1/capture", json={})
        assert response.status_code == 422  # Validation error


    def test_capture_conversation_missing_messages(self, client):
        """Test capturing without messages."""
        data = {
            "id": "test-123",
            "source": "cli",
            "messages": [],
            "context": {"workspace": "test"},
            "type": "research",
        }
        response = client.post("/api/v1/capture", json=data)
        # Should either succeed or return validation error
        assert response.status_code in [201, 422]


class TestRefineEndpoints:
    """Tests for refine endpoints."""

    def test_refine_conversation(self, client, sample_capture):
        """Test refining a conversation."""
        # First capture
        client.post("/api/v1/capture", json=sample_capture.model_dump())

        # Then refine
        refine_request = {"capture_id": sample_capture.id}
        refine_response = client.post("/api/v1/refine", json=refine_request)

        # With mock provider, should succeed
        assert refine_response.status_code == 200
        data = refine_response.json()
        assert "markdown_path" in data
        assert data["status"] == "completed"


    def test_refine_nonexistent_capture(self, client):
        """Test refining a non-existent capture."""
        refine_request = {"capture_id": "nonexistent-id"}
        refine_response = client.post("/api/v1/refine", json=refine_request)

        assert refine_response.status_code == 404


    def test_refine_with_template(self, client, sample_capture):
        """Test refining with a custom template."""
        # Capture first
        client.post("/api/v1/capture", json=sample_capture.model_dump())

        # Refine with template
        refine_request = {
            "capture_id": sample_capture.id,
            "template": "research"
        }
        refine_response = client.post("/api/v1/refine", json=refine_request)

        assert refine_response.status_code == 200


class TestListCaptures:
    """Tests for list captures endpoint."""

    def test_list_captures_empty(self, client):
        """Test listing captures when database is empty."""
        # Note: Database may have data from previous tests
        # Just verify the structure is correct
        response = client.get("/api/v1/captures")
        assert response.status_code == 200
        data = response.json()
        assert "captures" in data
        assert "total" in data
        assert isinstance(data["captures"], list)
        assert isinstance(data["total"], int)


    def test_list_captures_with_data(self, client, sample_capture):
        """Test listing captures with data."""
        # Create multiple captures
        for i in range(3):
            capture = CaptureRequest(
                id=f"test-{i}",
                source=CaptureSource.CLI,
                messages=[Message(role="user", content=f"Message {i}")],
                context=Context(workspace="test"),
                type=DocumentType.RESEARCH,
                timestamp=1234567890.0 + i,
            )
            client.post("/api/v1/capture", json=capture.model_dump())

        # List captures
        response = client.get("/api/v1/captures")
        assert response.status_code == 200
        data = response.json()
        assert len(data["captures"]) >= 3
        assert data["total"] >= 3


    def test_list_captures_with_limit(self, client):
        """Test listing captures with limit."""
        # Create multiple captures
        for i in range(10):
            capture = CaptureRequest(
                id=f"test-limit-{i}",
                source=CaptureSource.CLI,
                messages=[Message(role="user", content=f"Message {i}")],
                context=Context(workspace="test"),
                type=DocumentType.RESEARCH,
                timestamp=1234567890.0 + i,
            )
            client.post("/api/v1/capture", json=capture.model_dump())

        # List with limit
        response = client.get("/api/v1/captures?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["captures"]) == 5
        assert data["limit"] == 5


    def test_list_captures_with_offset(self, client):
        """Test listing captures with offset."""
        # Create captures
        for i in range(5):
            capture = CaptureRequest(
                id=f"test-offset-{i}",
                source=CaptureSource.CLI,
                messages=[Message(role="user", content=f"Message {i}")],
                context=Context(workspace="test"),
                type=DocumentType.RESEARCH,
                timestamp=1234567890.0 + i,
            )
            client.post("/api/v1/capture", json=capture.model_dump())

        # List with offset
        response = client.get("/api/v1/captures?offset=2")
        assert response.status_code == 200
        data = response.json()
        assert data["offset"] == 2


    def test_list_captures_with_type_filter(self, client):
        """Test listing captures filtered by type."""
        # Create different types
        research = CaptureRequest(
            id="research-1",
            source=CaptureSource.CLI,
            messages=[Message(role="user", content="Research question")],
            context=Context(workspace="test"),
            type=DocumentType.RESEARCH,
        )

        issue = CaptureRequest(
            id="issue-1",
            source=CaptureSource.CLI,
            messages=[Message(role="user", content="Bug report")],
            context=Context(workspace="test"),
            type=DocumentType.ISSUE,
        )

        client.post("/api/v1/capture", json=research.model_dump())
        client.post("/api/v1/capture", json=issue.model_dump())

        # Filter by research type
        response = client.get("/api/v1/captures?doc_type=research")
        assert response.status_code == 200
        data = response.json()
        assert all(c["type"] == "research" for c in data["captures"])


class TestGetCapture:
    """Tests for get single capture endpoint."""

    def test_get_capture(self, client, sample_capture):
        """Test getting a specific capture."""
        # Create capture
        client.post("/api/v1/capture", json=sample_capture.model_dump())

        # Get capture
        response = client.get(f"/api/v1/captures/{sample_capture.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_capture.id
        assert data["type"] == sample_capture.type.value
        assert data["topic"] == sample_capture.topic
        assert "messages" in data
        assert len(data["messages"]) == 2


    def test_get_nonexistent_capture(self, client):
        """Test getting a non-existent capture."""
        response = client.get("/api/v1/captures/nonexistent-id")
        assert response.status_code == 404


class TestDeleteCapture:
    """Tests for delete capture endpoint."""

    def test_delete_capture(self, client, sample_capture):
        """Test deleting a capture."""
        # Create capture
        client.post("/api/v1/capture", json=sample_capture.model_dump())

        # Delete capture
        response = client.delete(f"/api/v1/captures/{sample_capture.id}")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["id"] == sample_capture.id

        # Verify it's deleted
        get_response = client.get(f"/api/v1/captures/{sample_capture.id}")
        assert get_response.status_code == 404


    def test_delete_nonexistent_capture(self, client):
        """Test deleting a non-existent capture."""
        response = client.delete("/api/v1/captures/nonexistent-id")
        assert response.status_code == 404


class TestConfigEndpoints:
    """Tests for configuration endpoints."""

    def test_get_config(self, client):
        """Test getting configuration."""
        response = client.get("/api/v1/config")
        assert response.status_code == 200
        data = response.json()
        assert "config" in data
        # Sensitive data should be excluded
        # (implementation dependent)
