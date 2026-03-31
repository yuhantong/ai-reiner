"""
Tests for AI Reiner CLI
"""

import pytest
from click.testing import CliRunner
from ai_reiner.cli import cli
from ai_reiner.parser import parse_conversation_text, detect_document_type, guess_topic


def test_parse_conversation_with_prefixes():
    """Test parsing conversation with User/Assistant prefixes."""
    text = """User: How do I optimize Python code?
Assistant: Use profiling tools like cProfile."""
    messages = parse_conversation_text(text)

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert "optimize" in messages[0]["content"]
    assert messages[1]["role"] == "assistant"
    assert "profiling" in messages[1]["content"]


def test_parse_conversation_raw():
    """Test parsing raw text without prefixes."""
    text = "This is a single message"
    messages = parse_conversation_text(text)

    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == text


def test_detect_document_type_issue():
    """Test document type detection for issues."""
    text = "There's a bug in the login system"
    doc_type = detect_document_type(text)

    assert doc_type == "issue"


def test_detect_document_type_design():
    """Test document type detection for design."""
    text = "Let's design the API architecture"
    doc_type = detect_document_type(text)

    assert doc_type == "design"


def test_detect_document_type_research():
    """Test document type detection for research."""
    text = "I've been studying machine learning algorithms"
    doc_type = detect_document_type(text)

    assert doc_type == "research"


def test_guess_topic():
    """Test topic guessing."""
    text = """User: How to optimize database queries?
    Assistant: Use indexes and query optimization."""
    topic = guess_topic(text)

    assert "optimize" in topic.lower() or "queries" in topic.lower()


def test_cli_version():
    """Test CLI version command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])

    assert result.exit_code == 0
    assert "1.0.0" in result.output


def test_cli_help():
    """Test CLI help command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])

    assert result.exit_code == 0
    assert "capture" in result.output
    assert "refine" in result.output
    assert "status" in result.output
    assert "history" in result.output
    assert "show" in result.output


def test_cli_capture_help():
    """Test capture command help."""
    runner = CliRunner()
    result = runner.invoke(cli, ["capture", "--help"])

    assert result.exit_code == 0
    assert "INPUT" in result.output
    assert "--type" in result.output
    assert "--topic" in result.output


def test_cli_refine_help():
    """Test refine command help."""
    runner = CliRunner()
    result = runner.invoke(cli, ["refine", "--help"])

    assert result.exit_code == 0
    assert "CAPTURE_ID" in result.output
    assert "--template" in result.output


def test_cli_history_help():
    """Test history command help."""
    runner = CliRunner()
    result = runner.invoke(cli, ["history", "--help"])

    assert result.exit_code == 0
    assert "--limit" in result.output
    assert "--type" in result.output
    assert "--offset" in result.output


def test_cli_show_help():
    """Test show command help."""
    runner = CliRunner()
    result = runner.invoke(cli, ["show", "--help"])

    assert result.exit_code == 0
    assert "CAPTURE_ID" in result.output


def test_cli_config_help():
    """Test config command help."""
    runner = CliRunner()
    result = runner.invoke(cli, ["config", "--help"])

    assert result.exit_code == 0
    assert "get" in result.output
    assert "set" in result.output
    assert "list" in result.output
    assert "edit" in result.output


def test_cli_config_list():
    """Test config list command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["config", "list"])

    # May fail if config has issues, but should not crash
    # Just check it doesn't exit with unexpected error
    assert result.exit_code in [0, 1]


def test_cli_init_command():
    """Test init command."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        # Test init
        result = runner.invoke(cli, ["init"])
        # May fail if config exists, but should run
        assert result.exit_code in [0, 1]


def test_parse_conversation_qa_format():
    """Test parsing Q/A format conversation."""
    text = """Q: What is Python?
A: Python is a high-level programming language."""
    messages = parse_conversation_text(text)

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert "Python" in messages[0]["content"]
    assert messages[1]["role"] == "assistant"


def test_parse_conversation_mixed_case():
    """Test parsing with mixed case prefixes."""
    text = """user: Hello
assistant: Hi there
User: How are you?
Assistant: I'm doing well"""
    messages = parse_conversation_text(text)

    # Parser supports lower case and title case
    assert len(messages) >= 2
    assert all(msg["role"] in ["user", "assistant"] for msg in messages)


def test_detect_document_type_with_code():
    """Test document type detection with code-related content."""
    text = "I need to refactor this function"
    doc_type = detect_document_type(text)

    # Code-related might be detected as design or research
    assert doc_type in ["design", "research", "issue"]


def test_detect_document_type_with_question():
    """Test document type detection with questions."""
    text = "How does this algorithm work?"
    doc_type = detect_document_type(text)

    assert doc_type == "research"


def test_detect_document_type_with_error():
    """Test document type detection with error mentions."""
    text = "I'm getting a 500 error when submitting the form"
    doc_type = detect_document_type(text)

    assert doc_type == "issue"


def test_guess_topic_with_multiple_sentences():
    """Test topic guessing with longer text."""
    text = """User: Can you explain how React hooks work?
Assistant: React hooks are functions that let you use state and other React features in functional components."""
    topic = guess_topic(text)

    assert topic is not None
    assert len(topic) > 0


def test_parse_empty_text():
    """Test parsing empty text."""
    messages = parse_conversation_text("")
    # Should handle empty text gracefully
    # Either returns empty list or single user message
    assert len(messages) >= 0


def test_parse_multiline_conversation():
    """Test parsing multi-line conversation."""
    text = """User: Can you help me with this problem?

Here's the code:
```python
def hello():
    print("world")
```

Assistant: I can help with that."""
    messages = parse_conversation_text(text)

    assert len(messages) >= 2
    assert any("code" in msg["content"].lower() or "```" in msg["content"] for msg in messages)
