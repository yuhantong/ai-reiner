"""
AI Reiner Server - Main Application Entry Point

A FastAPI service for refining AI conversations into structured Markdown documents.
"""

import logging
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config import get_settings
from api.routes import router
from services.websocket import get_connection_manager, ProgressEvent


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("refiner.log")
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """Application lifespan manager."""
    # Startup
    settings = get_settings()
    logger.info("=" * 60)
    logger.info("AI Reiner Server Starting")
    logger.info("=" * 60)
    logger.info(f"Provider: {settings.llm_provider}")
    logger.info(f"Model: {settings.llm_model}")
    logger.info(f"Data directory: {settings.data_dir}")
    logger.info(f"Output directory: {settings.output_dir}")
    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("AI Reiner Server Shutting Down")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app_instance = FastAPI(
        title="AI Reiner Server",
        description="A service for refining AI conversations into structured documents",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Configure CORS
    app_instance.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, restrict to specific origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app_instance.include_router(router)

    # Root endpoint
    @app_instance.get("/")
    async def root():
        return {
            "service": "AI Reiner Server",
            "version": "0.1.0",
            "status": "running",
            "docs": "/docs"
        }

    # WebSocket endpoint for real-time progress updates
    @app_instance.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        """WebSocket endpoint for real-time progress updates."""
        manager = get_connection_manager()
        await manager.connect(websocket)

        try:
            while True:
                # Receive messages from client (heartbeat, subscriptions, etc.)
                data = await websocket.receive_json()

                # Handle subscription requests
                if data.get("action") == "subscribe":
                    capture_id = data.get("capture_id")
                    if capture_id:
                        manager.subscribe(websocket, capture_id)
                        await websocket.send_json({
                            "event": "subscribed",
                            "capture_id": capture_id
                        })

                # Handle unsubscription requests
                elif data.get("action") == "unsubscribe":
                    capture_id = data.get("capture_id")
                    if capture_id:
                        manager.unsubscribe(websocket, capture_id)
                        await websocket.send_json({
                            "event": "unsubscribed",
                            "capture_id": capture_id
                        })

                # Echo back ping messages
                elif data.get("action") == "ping":
                    await websocket.send_json({"event": "pong"})

        except WebSocketDisconnect:
            manager.disconnect(websocket)
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            manager.disconnect(websocket)

    return app_instance


# Create global app instance for uvicorn reload
app = create_app()


def main():
    """Main entry point for running the server."""
    settings = get_settings()

    uvicorn.run(
        "main:app",  # Import string for reload support
        host=settings.host,
        port=settings.port,
        reload=True,  # Enable hot reload for development
        log_level=settings.log_level.lower(),
        app_dir=str(Path(__file__).parent),  # Set app directory
    )


if __name__ == "__main__":
    main()
