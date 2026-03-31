"""
AI Reiner Client

Communicates with the AI Reiner server.
"""

import requests
from pathlib import Path
from typing import Dict, Any, Optional
import json


class ReinerClient:
    """Client for AI Reiner server API."""

    def __init__(self, base_url: str = "http://localhost:7654", timeout: int = 120):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def health_check(self) -> Dict[str, Any]:
        """Check server health."""
        response = self.session.get(f"{self.base_url}/health", timeout=10)
        response.raise_for_status()
        return response.json()

    def get_config(self) -> Dict[str, Any]:
        """Get server configuration."""
        response = self.session.get(f"{self.base_url}/api/v1/config", timeout=10)
        response.raise_for_status()
        return response.json()

    def capture_conversation(
        self,
        messages: list,
        source: str = "cli",
        context: Optional[Dict[str, Any]] = None,
        doc_type: str = "research",
        topic: Optional[str] = None,
        tags: Optional[list] = None,
    ) -> Dict[str, Any]:
        """
        Capture a conversation.

        Args:
            messages: List of message dicts with 'role' and 'content'
            source: Capture source (cli, vscode, etc.)
            context: Context information (workspace, file, etc.)
            doc_type: Document type (research, design, issue)
            topic: Optional topic/title
            tags: Optional tags

        Returns:
            Capture response with capture ID
        """
        # Build context
        if context is None:
            context = self._get_default_context()

        payload = {
            "source": source,
            "messages": messages,
            "context": context,
            "type": doc_type,
        }

        if topic:
            payload["topic"] = topic
        if tags:
            payload["tags"] = tags

        response = self.session.post(
            f"{self.base_url}/api/v1/capture",
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def refine_conversation(
        self,
        capture_id: str,
        template: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Refine a captured conversation.

        Args:
            capture_id: ID of captured conversation
            template: Optional template name

        Returns:
            Refine response with markdown path
        """
        payload = {"capture_id": capture_id}
        if template:
            payload["template"] = template

        response = self.session.post(
            f"{self.base_url}/api/v1/refine",
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def list_captures(
        self,
        limit: int = 50,
        offset: int = 0,
        doc_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        List all captured conversations.

        Args:
            limit: Maximum number of captures to return
            offset: Number of captures to skip
            doc_type: Optional filter by document type

        Returns:
            Dictionary with captures list and metadata
        """
        params = {"limit": limit, "offset": offset}
        if doc_type:
            params["doc_type"] = doc_type

        response = self.session.get(
            f"{self.base_url}/api/v1/captures",
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def get_capture(self, capture_id: str) -> Dict[str, Any]:
        """
        Get a specific captured conversation.

        Args:
            capture_id: ID of the capture

        Returns:
            Full capture details
        """
        response = self.session.get(
            f"{self.base_url}/api/v1/captures/{capture_id}",
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def delete_capture(self, capture_id: str) -> Dict[str, Any]:
        """
        Delete a captured conversation.

        Args:
            capture_id: ID of the capture to delete

        Returns:
            Success message
        """
        response = self.session.delete(
            f"{self.base_url}/api/v1/captures/{capture_id}",
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def capture_and_refine(
        self,
        messages: list,
        source: str = "cli",
        context: Optional[Dict[str, Any]] = None,
        doc_type: str = "research",
        topic: Optional[str] = None,
        tags: Optional[list] = None,
        template: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Capture and refine in one call.

        Returns:
            Refine response with markdown path
        """
        # First capture
        capture_result = self.capture_conversation(
            messages=messages,
            source=source,
            context=context,
            doc_type=doc_type,
            topic=topic,
            tags=tags,
        )

        # Then refine
        refine_result = self.refine_conversation(
            capture_id=capture_result["id"],
            template=template,
        )

        return refine_result

    def _get_default_context(self) -> Dict[str, Any]:
        """Get default context from current environment."""
        import os
        import subprocess

        context = {
            "workspace": os.path.basename(os.getcwd()),
            "active_file": None,
            "git_branch": None,
            "language": None,
        }

        # Try to get git branch
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                context["git_branch"] = result.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        return context
