"""
Input parsing utilities
"""

import re
from typing import List, Dict, Tuple
from enum import Enum


class DocumentType(str, Enum):
    """Document type enumeration."""
    RESEARCH = "research"
    DESIGN = "design"
    ISSUE = "issue"


def parse_conversation_text(text: str) -> List[Dict[str, str]]:
    """
    Parse text into conversation messages.

    Supports various formats:
    - "User:" / "Assistant:" prefixes
    - "Q:" / "A:" prefixes
    - "You:" / "AI:" prefixes
    - Raw text (treated as single user message)

    Args:
        text: Raw conversation text

    Returns:
        List of message dicts with 'role' and 'content'
    """
    messages = []
    current_role = None
    current_content = []

    # Define patterns
    patterns = [
        (r"^(User|user|YOU|you):\s*", "user"),
        (r"^(Assistant|assistant|AI|ai):\s*", "assistant"),
        (r"^(Q|q|Question|question):\s*", "user"),
        (r"^(A|a|Answer|answer):\s*", "assistant"),
        (r"^>\s*", "user"),  # Quote style
    ]

    lines = text.split("\n")

    for line in lines:
        matched = False
        for pattern, role in patterns:
            if re.match(pattern, line):
                # Save previous message if exists
                if current_role and current_content:
                    messages.append({
                        "role": current_role,
                        "content": "\n".join(current_content).strip()
                    })

                # Start new message
                current_role = role
                current_content = [re.sub(pattern, "", line, count=1)]
                matched = True
                break

        if not matched:
            if current_role is not None:
                current_content.append(line)

    # Add last message
    if current_role and current_content:
        messages.append({
            "role": current_role,
            "content": "\n".join(current_content).strip()
        })

    # If no messages parsed, treat entire text as user message
    if not messages:
        messages.append({
            "role": "user",
            "content": text.strip()
        })

    return messages


def detect_document_type(text: str, default: str = "research") -> str:
    """
    Detect document type from content.

    Args:
        text: Conversation text
        default: Default type if detection fails

    Returns:
        Detected document type
    """
    text_lower = text.lower()

    # Issue indicators
    if any(keyword in text_lower for keyword in [
        "bug", "error", "issue", "problem", "fix", "crash",
        "fail", "broken", "not working", "exception", "debug"
    ]):
        return DocumentType.ISSUE

    # Design indicators
    if any(keyword in text_lower for keyword in [
        "design", "architecture", "pattern", "structure",
        "implement", "refactor", "api", "interface"
    ]):
        return DocumentType.DESIGN

    # Research indicators (default)
    return DocumentType.RESEARCH


def guess_topic(text: str, doc_type: str = None) -> str:
    """
    Guess topic/title from conversation.

    Args:
        text: Conversation text
        doc_type: Document type (for context)

    Returns:
        Guessed topic/title
    """
    lines = text.strip().split("\n")

    # Try first line as title
    if lines:
        first_line = lines[0].strip()
        # Remove common prefixes
        for prefix in ["User:", "user:", "YOU:", "Q:", "Question:", ">"]:
            if first_line.startswith(prefix):
                first_line = first_line[len(prefix):].strip()
                break

        # If it's a reasonable length, use it
        if 3 < len(first_line) < 100:
            return first_line[:50]  # Truncate if too long

    # Fallback to document type
    if doc_type == DocumentType.ISSUE:
        return "问题排查"
    elif doc_type == DocumentType.DESIGN:
        return "设计讨论"
    else:
        return "研究笔记"


def extract_code_blocks(text: str) -> List[Dict[str, str]]:
    """
    Extract code blocks from text.

    Args:
        text: Text to parse

    Returns:
        List of code block dicts with 'language' and 'code'
    """
    pattern = r"```(\w*)\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)

    return [
        {
            "language": lang or "text",
            "code": code.strip(),
        }
        for lang, code in matches
    ]
