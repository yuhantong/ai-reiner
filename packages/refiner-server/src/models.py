"""
AI Reiner Data Models

Defines data structures for capture requests, refined documents, and API responses.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from uuid import uuid4
from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    """Document type enumeration."""
    RESEARCH = "research"
    DESIGN = "design"
    ISSUE = "issue"


class CaptureSource(str, Enum):
    """Capture source enumeration."""
    VSCODE = "vscode"
    CLI = "cli"


class Message(BaseModel):
    """A single message in a conversation."""
    role: str = Field(..., description="Message role: user or assistant")
    content: str = Field(..., description="Message content")
    timestamp: Optional[float] = Field(default=None, description="Unix timestamp")


class CodeBlock(BaseModel):
    """A code block extracted from conversation."""
    language: str = Field(..., description="Programming language")
    code: str = Field(..., description="Code content")
    context: Optional[str] = Field(default=None, description="File or context description")


class Context(BaseModel):
    """Context information for a capture."""
    workspace: str = Field(..., description="Workspace name")
    active_file: Optional[str] = Field(default=None, description="Currently active file")
    git_branch: Optional[str] = Field(default=None, description="Current git branch")
    language: Optional[str] = Field(default=None, description="Programming language")


class CaptureRequest(BaseModel):
    """Request to capture a conversation."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique capture ID")
    timestamp: float = Field(default_factory=lambda: datetime.now().timestamp(), description="Capture timestamp")
    source: CaptureSource = Field(..., description="Source of the capture")
    messages: List[Message] = Field(..., description="Conversation messages")
    context: Context = Field(..., description="Capture context")
    type: DocumentType = Field(..., description="Document type")
    topic: Optional[str] = Field(default=None, description="User-specified topic")
    tags: Optional[List[str]] = Field(default_factory=list, description="Auto or manual tags")
    code_blocks: Optional[List[CodeBlock]] = Field(default_factory=list, description="Extracted code blocks")


class CaptureStatus(str, Enum):
    """Capture processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class CaptureResponse(BaseModel):
    """Response to a capture request."""
    id: str = Field(..., description="Capture ID")
    status: CaptureStatus = Field(..., description="Processing status")
    message: Optional[str] = Field(default=None, description="Status message")
    created_at: str = Field(default="", description="ISO timestamp")


class RefinedContent(BaseModel):
    """Refined content extracted from conversation."""
    summary: str = Field(..., description="Core summary")
    key_points: List[str] = Field(default_factory=list, description="Key points")
    data_tables: Optional[List[Dict[str, Any]]] = Field(default=None, description="Data comparison tables")
    diagrams: Optional[List[Dict[str, Any]]] = Field(default=None, description="Mermaid diagrams")
    code_snippets: Optional[List[Dict[str, Any]]] = Field(default=None, description="Code snippets")
    conclusion: Optional[str] = Field(default=None, description="Conclusion and recommendations")


class DocumentMetadata(BaseModel):
    """Metadata for a refined document."""
    title: str = Field(..., description="Document title")
    date: str = Field(..., description="ISO 8601 date")
    tags: List[str] = Field(default_factory=list, description="Document tags")
    project: str = Field(..., description="Project name")
    type: DocumentType = Field(..., description="Document type")
    source_id: str = Field(..., description="Original capture ID")


class RefinedDocument(BaseModel):
    """A refined document ready to be rendered as Markdown."""
    metadata: DocumentMetadata = Field(..., description="Document metadata")
    content: RefinedContent = Field(..., description="Refined content")


class RefineRequest(BaseModel):
    """Request to refine a captured conversation."""
    capture_id: str = Field(..., description="Capture ID to refine")
    template: Optional[str] = Field(default=None, description="Optional custom template name")


class RefineResponse(BaseModel):
    """Response to a refine request."""
    document_id: str = Field(..., description="Document ID")
    markdown_path: str = Field(..., description="Path to generated Markdown file")
    preview: str = Field(..., description="First 500 characters of the document")
    status: str = Field(..., description="Processing status")


class TemplateInfo(BaseModel):
    """Information about a template."""
    name: str = Field(..., description="Template name")
    description: Optional[str] = Field(default=None, description="Template description")
    type: DocumentType = Field(..., description="Template type")


class TemplatesResponse(BaseModel):
    """Response to a templates list request."""
    templates: List[TemplateInfo] = Field(..., description="Available templates")
    default: str = Field(..., description="Default template name")


class ErrorResponse(BaseModel):
    """Error response."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(default=None, description="Detailed error information")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Service version")


class ConfigResponse(BaseModel):
    """Configuration response."""
    config: Dict[str, Any] = Field(..., description="Current configuration")
