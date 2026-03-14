"""
WebSocket Voice Endpoint - Real-time voice conversation handling
"""
import json
import uuid
import time
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.voice.pipeline import voice_pipeline
from app.memory.session_memory import session_memory
from app.monitoring.latency import latency_monitor
import structlog

logger = structlog.get_logger()

router = APIRouter(tags=["Voice"])


class ConnectionManager:
    """Manage active WebSocket connections for voice calls."""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info("websocket_connected", session_id=session_id)

    def disconnect(self, session_id: str):
        self.active_connections.pop(session_id, None)
        logger.info("websocket_disconnected", session_id=session_id)

    async def send_json(self, session_id: str, data: dict):
        ws = self.active_connections.get(session_id)
        if ws:
            await ws.send_json(data)

    async def send_bytes(self, session_id: str, data: bytes):
        ws = self.active_connections.get(session_id)
        if ws:
            await ws.send_bytes(data)


connection_manager = ConnectionManager()


@router.websocket("/ws/voice/{session_id}")
async def voice_websocket(websocket: WebSocket, session_id: Optional[str] = None):
    """
    WebSocket endpoint for real-time voice conversations.
    
    Protocol:
    - Client sends: binary audio chunks (WebM/PCM)
    - Client sends: JSON control messages { "type": "start" | "end" | "interrupt", ... }
    - Server sends: JSON { "type": "transcript" | "response" | "metrics", ... }
    - Server sends: binary audio response chunks
    """
    if not session_id:
        session_id = str(uuid.uuid4())

    await connection_manager.connect(websocket, session_id)

    try:
        # Wait for session initialization
        init_data = await websocket.receive_json()
        patient_id = init_data.get("patient_id")
        language = init_data.get("language", "en")

        # Start voice session
        await voice_pipeline.start_session(session_id, patient_id, language)

        # Send session started confirmation
        await websocket.send_json({
            "type": "session_started",
            "session_id": session_id,
            "language": language,
        })

        # Main conversation loop
        while True:
            message = await websocket.receive()

            if "bytes" in message:
                # Audio data received
                audio_data = message["bytes"]
                logger.info("received_audio_bytes", session_id=session_id, length=len(audio_data))
                
                result = await voice_pipeline.process_audio_chunk(
                    session_id, audio_data, is_final=True
                )

                if result:
                    logger.info("audio_processing_success", session_id=session_id)
                    # Send transcript
                    await websocket.send_json({
                        "type": "transcript",
                        "text": result["transcript"],
                        "language": result["language"],
                    })

                    # Send agent response text
                    await websocket.send_json({
                        "type": "response",
                        "text": result["response_text"],
                        "reasoning_trace": result["reasoning_trace"],
                        "tools_used": result["tools_used"],
                    })

                    # Send audio response
                    if result.get("audio_response"):
                        await websocket.send_bytes(result["audio_response"])

                    # Send metrics
                    await websocket.send_json({
                        "type": "metrics",
                        "data": result["metrics"],
                    })

            elif "text" in message:
                # Control message
                control = json.loads(message["text"])
                msg_type = control.get("type")

                if msg_type == "interrupt":
                    await voice_pipeline.handle_interrupt(session_id)
                    await websocket.send_json({"type": "interrupted"})

                elif msg_type == "end":
                    break

                elif msg_type == "text_message":
                    # Text-only mode (for testing)
                    text = control.get("text", "")
                    from app.agent.orchestrator import agent_orchestrator
                    history = await session_memory.get_conversation_history(session_id)

                    result = await agent_orchestrator.process_message(
                        user_message=text,
                        session_id=session_id,
                        language=language,
                        conversation_history=history,
                    )

                    await session_memory.add_message(session_id, "user", text)
                    await session_memory.add_message(session_id, "assistant", result["response"])

                    await websocket.send_json({
                        "type": "response",
                        "text": result["response"],
                        "reasoning_trace": result["reasoning_trace"],
                        "tools_used": result["tools_used"],
                        "inference_time_ms": result["inference_time_ms"],
                    })

    except WebSocketDisconnect:
        logger.info("websocket_disconnect", session_id=session_id)
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        logger.error("websocket_error", session_id=session_id, error=str(e), traceback=error_trace)
    finally:
        # End session and clean up
        summary = await voice_pipeline.end_session(session_id)
        connection_manager.disconnect(session_id)
