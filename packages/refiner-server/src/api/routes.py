"""
AI Reiner API Routes

FastAPI routes for the refiner server.
"""

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
import logging
from datetime import datetime

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import models module
from models import (
    CaptureRequest,
    CaptureResponse,
    CaptureStatus,
    RefineRequest,
    RefineResponse,
    HealthResponse,
    ErrorResponse,
    RefinedDocument,
    DocumentMetadata,
)
from services.llm import get_llm_service
from services.template import get_template_service
from services.websocket import get_connection_manager, ProgressEvent
from config import get_settings
from database import get_database


logger = logging.getLogger(__name__)

# Database connection
db = get_database()


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok", version="0.1.0")


@router.post("/api/v1/capture", response_model=CaptureResponse, status_code=status.HTTP_201_CREATED)
async def capture_conversation(request: CaptureRequest):
    """
    Capture a conversation for later refinement.

    Args:
        request: Capture request with conversation data

    Returns:
        CaptureResponse with capture ID and status
    """
    try:
        # Save to database
        success = db.save_capture(request)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save capture"
            )

        logger.info(f"Captured conversation {request.id} of type {request.type.value}")

        # Convert timestamp to ISO format
        created_iso = datetime.fromtimestamp(request.timestamp).isoformat()

        return CaptureResponse(
            id=request.id,
            status=CaptureStatus.PENDING,
            message="Conversation captured successfully",
            created_at=created_iso,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error capturing conversation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to capture conversation: {str(e)}"
        )


@router.post("/api/v1/refine", response_model=RefineResponse)
async def refine_conversation(request: RefineRequest):
    """
    Refine a captured conversation into a structured document.

    Args:
        request: Refine request with capture ID

    Returns:
        RefineResponse with document path and preview
    """
    try:
        # Get connection manager for WebSocket progress updates
        manager = get_connection_manager()

        # Get the capture from database
        capture_dict = db.get_capture(request.capture_id)
        if not capture_dict:
            await manager.send_to_subscribers(
                "error",
                {"error": f"Capture {request.capture_id} not found"},
                request.capture_id
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Capture {request.capture_id} not found"
            )

        logger.info(f"Refining conversation {request.capture_id}")

        # Send started event
        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.started(request.capture_id).to_dict(),
            request.capture_id
        )

        # Convert dict back to CaptureRequest
        # Note: This is a simplified conversion - in production you'd want proper deserialization
        from models import Context, Message

        messages = [
            Message(role=msg["role"], content=msg["content"])
            for msg in capture_dict["messages"]
        ]

        capture = CaptureRequest(
            id=capture_dict["id"],
            type=capture_dict["type"],
            topic=capture_dict["topic"],
            source=capture_dict["source"],
            tags=capture_dict.get("tags"),
            messages=messages,
            context=Context(
                workspace=capture_dict["context"]["workspace"],
                active_file=capture_dict["context"]["active_file"],
                git_branch=capture_dict["context"]["git_branch"],
                language=capture_dict["context"]["language"],
            ),
            timestamp=capture_dict["timestamp"],
        )

        # Call LLM service to refine
        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.progress(request.capture_id, 30, "Loading LLM service").to_dict(),
            request.capture_id
        )

        llm_service = get_llm_service()

        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.progress(request.capture_id, 50, "Processing with LLM").to_dict(),
            request.capture_id
        )

        refined_content = await llm_service.refine_conversation(capture)

        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.progress(request.capture_id, 70, "Building document structure").to_dict(),
            request.capture_id
        )

        # Build the refined document
        from models import RefinedDocument, DocumentMetadata
        from datetime import datetime

        document = RefinedDocument(
            metadata=DocumentMetadata(
                title=capture.topic or f"{capture.context.workspace} - {capture.type.value}",
                date=datetime.now().isoformat(),
                tags=capture.tags or [capture.type.value, capture.context.workspace],
                project=capture.context.workspace,
                type=capture.type,
                source_id=capture.id,
            ),
            content=refined_content,
        )

        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.progress(request.capture_id, 85, "Rendering document with template").to_dict(),
            request.capture_id
        )

        # Render and save
        template_service = get_template_service()
        markdown_path = template_service.save_document(document, request.template)

        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.progress(request.capture_id, 95, "Finalizing document").to_dict(),
            request.capture_id
        )

        # Generate preview
        preview = document.content.summary[:500]
        if len(document.content.summary) > 500:
            preview += "..."

        logger.info(f"Refined document saved to {markdown_path}")

        # Send completion event
        await manager.send_to_subscribers(
            "progress",
            ProgressEvent.completed(request.capture_id, {
                "document_id": capture.id,
                "markdown_path": str(markdown_path),
                "preview": preview,
                "title": document.metadata.title,
                "type": document.metadata.type.value
            }).to_dict(),
            request.capture_id
        )

        return RefineResponse(
            document_id=capture.id,
            markdown_path=str(markdown_path),
            preview=preview,
            status="completed",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refining conversation: {str(e)}")
        # Send error event via WebSocket
        try:
            manager = get_connection_manager()
            await manager.send_to_subscribers(
                "error",
                ProgressEvent.error(request.capture_id, str(e)).to_dict(),
                request.capture_id
            )
        except Exception:
            pass  # Ignore WebSocket errors in exception handler
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to refine conversation: {str(e)}"
        )


@router.get("/api/v1/config")
async def get_config():
    """Get current configuration (excluding sensitive data)."""
    try:
        settings = get_settings()
        config_data = settings.model_dump()
        # Use effective model name
        config_data["llm_model"] = settings.effective_model
        return {"config": config_data}
    except Exception as e:
        logger.error(f"Error getting config: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get configuration: {str(e)}"
        )


@router.get("/api/v1/captures")
async def list_captures(
    limit: int = 50,
    offset: int = 0,
    doc_type: Optional[str] = None
):
    """
    List all captured conversations.

    Args:
        limit: Maximum number of captures to return
        offset: Number of captures to skip
        doc_type: Optional filter by document type

    Returns:
        List of captures with metadata
    """
    try:
        # Get captures from database
        captures = db.list_captures(
            limit=limit,
            offset=offset,
            doc_type=doc_type
        )

        # Get total count
        total = db.count_captures(doc_type=doc_type)

        # Convert to response format
        result = []
        for capture in captures:
            result.append({
                "id": capture["id"],
                "type": capture["type"],
                "topic": capture["topic"],
                "source": capture["source"],
                "message_count": capture["message_count"],
                "created_at": capture["created_at"],
                "status": "pending",
            })

        return {
            "captures": result,
            "total": total,
            "offset": offset,
            "limit": limit,
        }

    except Exception as e:
        logger.error(f"Error listing captures: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list captures: {str(e)}"
        )


@router.get("/api/v1/captures/{capture_id}")
async def get_capture(capture_id: str):
    """
    Get a specific captured conversation.

    Args:
        capture_id: ID of the capture

    Returns:
        Full capture details with messages
    """
    try:
        capture = db.get_capture(capture_id)

        if not capture:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Capture {capture_id} not found"
            )

        return capture

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting capture: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get capture: {str(e)}"
        )


@router.delete("/api/v1/captures/{capture_id}")
async def delete_capture(capture_id: str):
    """
    Delete a captured conversation.

    Args:
        capture_id: ID of the capture to delete

    Returns:
        Success message
    """
    try:
        deleted = db.delete_capture(capture_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Capture {capture_id} not found"
            )

        logger.info(f"Deleted capture {capture_id}")

        return {
            "message": f"Capture {capture_id} deleted successfully",
            "id": capture_id,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting capture: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete capture: {str(e)}"
        )


# ==================== LLM Provider Management ====================

from pydantic import BaseModel


class ProviderSwitchRequest(BaseModel):
    """Request model for switching providers."""
    provider: str


@router.get("/api/v1/provider")
async def get_provider_info():
    """
    Get information about the current LLM provider.

    Returns:
        Provider information including available models
    """
    try:
        llm_service = get_llm_service()
        return llm_service.get_provider_info()
    except Exception as e:
        logger.error(f"Error getting provider info: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get provider info: {str(e)}"
        )


@router.post("/api/v1/provider/switch")
async def switch_provider(request: ProviderSwitchRequest):
    """
    Switch to a different LLM provider at runtime.

    Args:
        request: Switch request with new provider name

    Returns:
        Switch confirmation with old and new provider
    """
    try:
        llm_service = get_llm_service()
        result = llm_service.switch_provider(request.provider)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error switching provider: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to switch provider: {str(e)}"
        )


# ==================== Deduplication & Association ====================

@router.get("/api/v1/captures/{capture_id}/similar")
async def find_similar_captures(
    capture_id: str,
    threshold: float = 0.7,
    limit: int = 10
):
    """
    Find captures similar to the given capture.

    Args:
        capture_id: ID of the capture
        threshold: Similarity threshold (0-1)
        limit: Maximum results

    Returns:
        List of similar captures
    """
    try:
        capture = db.get_capture(capture_id)
        if not capture:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Capture {capture_id} not found"
            )

        similar = db.find_similar_captures(
            topic=capture.get("topic", ""),
            doc_type=capture.get("type"),
            threshold=threshold,
            limit=limit
        )

        return {
            "capture_id": capture_id,
            "topic": capture.get("topic"),
            "similar_captures": similar
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding similar captures: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to find similar captures: {str(e)}"
        )


@router.get("/api/v1/captures/{capture_id}/related")
async def get_related_captures(capture_id: str, max_depth: int = 2):
    """
    Get captures related to the given capture.

    Args:
        capture_id: ID of the capture
        max_depth: Maximum relationship depth

    Returns:
        Related captures and associations
    """
    try:
        result = db.get_related_captures(capture_id, max_depth)
        return result

    except Exception as e:
        logger.error(f"Error getting related captures: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get related captures: {str(e)}"
        )


@router.post("/api/v1/captures/{capture_id}/associate")
async def create_association(
    capture_id: str,
    request: dict
):
    """
    Create an association between two captures.

    Args:
        capture_id: Primary capture ID
        request: {"related_id": str, "association_type": str}

    Returns:
        Association confirmation
    """
    try:
        related_id = request.get("related_id")
        association_type = request.get("association_type", "similar")

        if not related_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="related_id is required"
            )

        if related_id == capture_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot associate capture with itself"
            )

        success = db.create_association(capture_id, related_id, association_type)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create association"
            )

        return {
            "message": "Association created",
            "capture_id": capture_id,
            "related_id": related_id,
            "association_type": association_type
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating association: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create association: {str(e)}"
        )


@router.get("/api/v1/captures/{capture_id}/associations")
async def get_capture_associations(capture_id: str):
    """
    Get all associations for a capture.

    Args:
        capture_id: ID of the capture

    Returns:
        List of associations
    """
    try:
        associations = db.get_associations(capture_id)
        return {
            "capture_id": capture_id,
            "associations": associations
        }

    except Exception as e:
        logger.error(f"Error getting associations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get associations: {str(e)}"
        )


@router.get("/api/v1/search")
async def search_captures(
    q: str = "",
    tag: str = "",
    type: Optional[str] = None,
    limit: int = 20
):
    """
    Search captures by query text or tag.

    Args:
        q: Search query for topic/content
        tag: Tag to filter by
        type: Optional document type filter
        limit: Maximum results

    Returns:
        List of matching captures
    """
    try:
        if tag:
            # Search by tag
            results = db.search_by_tag(tag, limit)
        elif q:
            # Simple text search on topics
            if type:
                results = [
                    c for c in db.list_captures(limit=100, doc_type=type)
                    if q.lower() in c.get("topic", "").lower()
                ]
            else:
                results = [
                    c for c in db.list_captures(limit=100)
                    if q.lower() in c.get("topic", "").lower()
                ]
            results = results[:limit]
        else:
            # Return recent captures
            results = db.list_captures(limit=limit, doc_type=type)

        return {
            "query": q or tag,
            "type": type,
            "results": results,
            "total": len(results)
        }

    except Exception as e:
        logger.error(f"Error searching captures: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search: {str(e)}"
        )


# ==================== Template Management ====================

@router.get("/api/v1/templates")
async def list_templates():
    """
    List all available templates.

    Returns:
        List of template names and metadata
    """
    try:
        template_service = get_template_service()
        return template_service.list_templates()
    except Exception as e:
        logger.error(f"Error listing templates: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list templates: {str(e)}"
        )


@router.get("/api/v1/templates/{template_name}")
async def get_template(template_name: str):
    """
    Get a specific template content.

    Args:
        template_name: Name of the template

    Returns:
        Template content and metadata
    """
    try:
        template_service = get_template_service()
        template = template_service.get_template(template_name)

        if not template:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Template '{template_name}' not found"
            )

        return template
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting template: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get template: {str(e)}"
        )


@router.put("/api/v1/templates/{template_name}")
async def save_template(template_name: str, request: dict):
    """
    Save or update a template.

    Args:
        template_name: Name of the template
        request: Template content and metadata

    Returns:
        Save confirmation
    """
    try:
        template_service = get_template_service()

        # Extract template content and metadata
        content = request.get("content")
        description = request.get("description", "")

        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Template content is required"
            )

        template_service.save_custom_template(template_name, content, description)

        return {
            "message": f"Template '{template_name}' saved successfully",
            "name": template_name
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving template: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save template: {str(e)}"
        )


@router.delete("/api/v1/templates/{template_name}")
async def delete_template(template_name: str):
    """
    Delete a custom template.

    Args:
        template_name: Name of the template to delete

    Returns:
        Delete confirmation
    """
    try:
        template_service = get_template_service()

        # Prevent deletion of built-in templates
        if template_name in ["research", "design", "issue"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete built-in templates"
            )

        success = template_service.delete_template(template_name)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Template '{template_name}' not found"
            )

        return {
            "message": f"Template '{template_name}' deleted successfully",
            "name": template_name
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting template: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete template: {str(e)}"
        )


# Note: exception_handler is app-level, not router-level
# Remove this and let FastAPI handle exceptions automatically
# @router.exception_handler(Exception)
# async def global_exception_handler(request, exc):
#     """Global exception handler."""
#     logger.error(f"Unhandled exception: {str(exc)}")
#     return JSONResponse(
#         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#         content={"error": "Internal server error", "detail": str(exc)}
#     )
