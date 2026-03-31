"""
AI Reiner WebSocket Manager

Manages WebSocket connections for real-time progress updates.
"""

import logging
import json
from typing import Set, Dict, Any
from fastapi import WebSocket
from datetime import datetime


logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages active WebSocket connections."""

    def __init__(self):
        # active_connections: Dict[WebSocket, Dict[str, Any]] = {}
        # Stores WebSocket with metadata (user_id, subscriptions, etc.)
        self.active_connections: Dict[WebSocket, Dict[str, Any]] = {}

    async def connect(self, websocket: WebSocket, client_id: str = None):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections[websocket] = {
            "client_id": client_id or id(websocket),
            "connected_at": datetime.now().isoformat(),
            "subscriptions": set()
        }
        logger.info(f"WebSocket connected: {self.active_connections[websocket]['client_id']}")

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            client_id = self.active_connections[websocket]["client_id"]
            del self.active_connections[websocket]
            logger.info(f"WebSocket disconnected: {client_id}")

    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast a message to all connected clients."""
        if not self.active_connections:
            return

        # Create list of connected websockets to avoid modifying dict during iteration
        connections = list(self.active_connections.keys())

        for websocket in connections:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                # Remove failed connection
                self.disconnect(websocket)

    async def send_personal(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send a message to a specific client."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending to client: {e}")
            self.disconnect(websocket)

    async def send_to_subscribers(self, event_type: str, data: Dict[str, Any], capture_id: str = None):
        """Send an event to clients subscribed to a capture."""
        for websocket, metadata in list(self.active_connections.items()):
            # Send if subscribed to this capture or to all events
            if (capture_id and capture_id in metadata.get("subscriptions", set())) or not capture_id:
                try:
                    await websocket.send_json({
                        "event": event_type,
                        "data": data,
                        "timestamp": datetime.now().isoformat()
                    })
                except Exception as e:
                    logger.error(f"Error sending to subscriber: {e}")
                    self.disconnect(websocket)

    def subscribe(self, websocket: WebSocket, capture_id: str):
        """Subscribe a client to updates for a specific capture."""
        if websocket in self.active_connections:
            self.active_connections[websocket]["subscriptions"].add(capture_id)
            logger.info(f"Client subscribed to capture: {capture_id}")

    def unsubscribe(self, websocket: WebSocket, capture_id: str):
        """Unsubscribe a client from updates for a specific capture."""
        if websocket in self.active_connections:
            subscriptions = self.active_connections[websocket].get("subscriptions", set())
            subscriptions.discard(capture_id)


# Global connection manager instance
_manager: ConnectionManager = None


def get_connection_manager() -> ConnectionManager:
    """Get or create global connection manager instance."""
    global _manager
    if _manager is None:
        _manager = ConnectionManager()
    return _manager


class ProgressEvent:
    """Represents a progress event."""

    def __init__(
        self,
        event_type: str,
        capture_id: str,
        stage: str,
        progress: int = 0,
        message: str = "",
        data: Dict[str, Any] = None
    ):
        self.event_type = event_type
        self.capture_id = capture_id
        self.stage = stage
        self.progress = progress
        self.message = message
        self.data = data or {}
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary."""
        return {
            "event": self.event_type,
            "capture_id": self.capture_id,
            "stage": self.stage,
            "progress": self.progress,
            "message": self.message,
            "data": self.data,
            "timestamp": self.timestamp
        }

    @classmethod
    def started(cls, capture_id: str) -> "ProgressEvent":
        """Create a started event."""
        return cls("progress", capture_id, "started", 0, "Processing started")

    @classmethod
    def progress(cls, capture_id: str, progress: int, message: str) -> "ProgressEvent":
        """Create a progress update event."""
        return cls("progress", capture_id, "processing", progress, message)

    @classmethod
    def stage(cls, capture_id: str, stage: str, message: str) -> "ProgressEvent":
        """Create a stage change event."""
        return cls("progress", capture_id, stage, None, message)

    @classmethod
    def completed(cls, capture_id: str, result: Dict[str, Any]) -> "ProgressEvent":
        """Create a completed event."""
        return cls("progress", capture_id, "completed", 100, "Processing completed", result)

    @classmethod
    def error(cls, capture_id: str, error: str) -> "ProgressEvent":
        """Create an error event."""
        return cls("error", capture_id, "error", 0, error)
