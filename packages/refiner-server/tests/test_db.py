"""
Tests for AI Reiner Database
"""

import pytest
import tempfile
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database import Database
from models import CaptureRequest, DocumentType, CaptureSource, Message, Context


@pytest.fixture
def temp_db():
    """Create temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    db = Database(db_path=db_path)
    yield db

    # Cleanup
    Path(db_path).unlink(missing_ok=True)


@pytest.fixture
def sample_capture():
    """Sample capture request for testing."""
    return CaptureRequest(
        id="test-capture-123",
        source=CaptureSource.CLI,
        messages=[
            Message(role="user", content="How do I use pytest?"),
            Message(
                role="assistant",
                content="Pytest is a testing framework for Python..."
            ),
        ],
        context=Context(
            workspace="test-project",
            active_file="test_app.py",
            git_branch="feature/test",
            language="python",
        ),
        type=DocumentType.RESEARCH,
        topic="Pytest Testing Guide",
        tags=["testing", "python"],
        timestamp=1234567890.0,
    )


def test_database_init(temp_db):
    """Test database initialization."""
    assert temp_db.db_path.exists()
    assert temp_db.db_path.name.endswith(".db")


def test_save_capture(temp_db, sample_capture):
    """Test saving a capture to database."""
    success = temp_db.save_capture(sample_capture)
    assert success is True


def test_get_capture(temp_db, sample_capture):
    """Test retrieving a capture from database."""
    # Save first
    temp_db.save_capture(sample_capture)

    # Retrieve
    retrieved = temp_db.get_capture(sample_capture.id)

    assert retrieved is not None
    assert retrieved["id"] == sample_capture.id
    assert retrieved["type"] == sample_capture.type.value
    assert retrieved["topic"] == sample_capture.topic
    assert retrieved["source"] == sample_capture.source.value
    assert len(retrieved["messages"]) == 2
    assert retrieved["context"]["workspace"] == "test-project"


def test_get_nonexistent_capture(temp_db):
    """Test retrieving a non-existent capture."""
    result = temp_db.get_capture("nonexistent-id")
    assert result is None


def test_list_captures(temp_db):
    """Test listing captures from database."""
    # Create multiple captures
    captures = [
        CaptureRequest(
            id=f"capture-{i}",
            source=CaptureSource.CLI,
            messages=[Message(role="user", content=f"Message {i}")],
            context=Context(workspace="test"),
            type=DocumentType.RESEARCH,
            timestamp=1234567890.0 + i,
        )
        for i in range(5)
    ]

    for capture in captures:
        temp_db.save_capture(capture)

    # List all
    result = temp_db.list_captures()
    assert len(result) == 5

    # Test limit
    result = temp_db.list_captures(limit=3)
    assert len(result) == 3

    # Test offset
    result = temp_db.list_captures(limit=2, offset=2)
    assert len(result) == 2


def test_list_captures_with_filter(temp_db):
    """Test listing captures with type filter."""
    # Create captures of different types
    research_capture = CaptureRequest(
        id="research-1",
        source=CaptureSource.CLI,
        messages=[Message(role="user", content="Research question")],
        context=Context(workspace="test"),
        type=DocumentType.RESEARCH,
        timestamp=1234567890.0,
    )

    issue_capture = CaptureRequest(
        id="issue-1",
        source=CaptureSource.CLI,
        messages=[Message(role="user", content="Bug report")],
        context=Context(workspace="test"),
        type=DocumentType.ISSUE,
        timestamp=1234567891.0,
    )

    temp_db.save_capture(research_capture)
    temp_db.save_capture(issue_capture)

    # Filter by type
    research_only = temp_db.list_captures(doc_type="research")
    assert len(research_only) == 1
    assert research_only[0]["type"] == "research"

    issue_only = temp_db.list_captures(doc_type="issue")
    assert len(issue_only) == 1
    assert issue_only[0]["type"] == "issue"


def test_count_captures(temp_db):
    """Test counting captures."""
    # Empty database
    count = temp_db.count_captures()
    assert count == 0

    # Add captures
    for i in range(3):
        capture = CaptureRequest(
            id=f"capture-{i}",
            source=CaptureSource.CLI,
            messages=[Message(role="user", content=f"Message {i}")],
            context=Context(workspace="test"),
            type=DocumentType.RESEARCH,
            timestamp=1234567890.0 + i,
        )
        temp_db.save_capture(capture)

    count = temp_db.count_captures()
    assert count == 3


def test_delete_capture(temp_db, sample_capture):
    """Test deleting a capture."""
    # Save first
    temp_db.save_capture(sample_capture)

    # Verify it exists
    assert temp_db.get_capture(sample_capture.id) is not None

    # Delete
    success = temp_db.delete_capture(sample_capture.id)
    assert success is True

    # Verify it's gone
    assert temp_db.get_capture(sample_capture.id) is None


def test_delete_nonexistent_capture(temp_db):
    """Test deleting a non-existent capture."""
    success = temp_db.delete_capture("nonexistent-id")
    assert success is False


def test_cleanup_old_captures(temp_db):
    """Test cleaning up old captures."""
    import time

    # Create old capture (simulated)
    old_timestamp = time.time() - 40 * 86400  # 40 days ago
    old_capture = CaptureRequest(
        id="old-capture",
        source=CaptureSource.CLI,
        messages=[Message(role="user", content="Old message")],
        context=Context(workspace="test"),
        type=DocumentType.RESEARCH,
        timestamp=old_timestamp,
    )

    # Create recent capture
    recent_timestamp = time.time() - 1 * 86400  # 1 day ago
    recent_capture = CaptureRequest(
        id="recent-capture",
        source=CaptureSource.CLI,
        messages=[Message(role="user", content="Recent message")],
        context=Context(workspace="test"),
        type=DocumentType.RESEARCH,
        timestamp=recent_timestamp,
    )

    temp_db.save_capture(old_capture)
    temp_db.save_capture(recent_capture)

    # Cleanup captures older than 30 days
    deleted = temp_db.cleanup_old_captures(days=30)

    assert deleted == 1
    assert temp_db.get_capture("old-capture") is None
    assert temp_db.get_capture("recent-capture") is not None


def test_messages_json_serialization(temp_db, sample_capture):
    """Test that messages are correctly serialized/deserialized."""
    temp_db.save_capture(sample_capture)

    retrieved = temp_db.get_capture(sample_capture.id)

    assert len(retrieved["messages"]) == len(sample_capture.messages)
    assert retrieved["messages"][0]["role"] == sample_capture.messages[0].role
    assert retrieved["messages"][0]["content"] == sample_capture.messages[0].content


def test_tags_json_serialization(temp_db, sample_capture):
    """Test that tags are correctly serialized/deserialized."""
    temp_db.save_capture(sample_capture)

    retrieved = temp_db.get_capture(sample_capture.id)

    assert retrieved["tags"] == sample_capture.tags
    assert "testing" in retrieved["tags"]
    assert "python" in retrieved["tags"]


def test_context_serialization(temp_db, sample_capture):
    """Test that context is correctly serialized/deserialized."""
    temp_db.save_capture(sample_capture)

    retrieved = temp_db.get_capture(sample_capture.id)

    assert retrieved["context"]["workspace"] == sample_capture.context.workspace
    assert retrieved["context"]["active_file"] == sample_capture.context.active_file
    assert retrieved["context"]["git_branch"] == sample_capture.context.git_branch
    assert retrieved["context"]["language"] == sample_capture.context.language


def test_update_existing_capture(temp_db, sample_capture):
    """Test updating an existing capture."""
    # Save original
    temp_db.save_capture(sample_capture)

    # Update with new data
    updated_capture = CaptureRequest(
        id=sample_capture.id,  # Same ID
        source=sample_capture.source,
        messages=[Message(role="user", content="Updated message")],
        context=sample_capture.context,
        type=DocumentType.ISSUE,  # Changed type
        topic="Updated Topic",  # Changed topic
        timestamp=sample_capture.timestamp,
    )

    temp_db.save_capture(updated_capture)

    # Verify update
    retrieved = temp_db.get_capture(sample_capture.id)
    assert retrieved["type"] == "issue"
    assert retrieved["topic"] == "Updated Topic"
    assert len(retrieved["messages"]) == 1
    assert retrieved["messages"][0]["content"] == "Updated message"
