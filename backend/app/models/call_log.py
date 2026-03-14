"""
Call Log & Performance Metric Models
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Float, Text, Integer, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID, JSON
from app.database import Base
import enum


class CallDirection(str, enum.Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class CallLog(Base):
    __tablename__ = "call_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(100), nullable=False, index=True)
    patient_id = Column(UUID(as_uuid=True), nullable=True)
    direction = Column(SAEnum(CallDirection), nullable=False)

    # Call details
    phone_number = Column(String(20), nullable=True)
    language_detected = Column(String(5), default="en")
    duration_seconds = Column(Float, nullable=True)

    # Conversation
    transcript = Column(Text, nullable=True)
    agent_reasoning_trace = Column(JSON, nullable=True)
    intents_detected = Column(JSON, nullable=True)
    tools_used = Column(JSON, nullable=True)
    actions_taken = Column(JSON, nullable=True)

    # Timing
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    ended_at = Column(DateTime, nullable=True)

    # Performance
    avg_response_latency_ms = Column(Float, nullable=True)
    total_turns = Column(Integer, default=0)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<CallLog {self.session_id} ({self.direction.value})>"


class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(100), nullable=False, index=True)
    turn_number = Column(Integer, nullable=False)

    # Latency breakdown (milliseconds)
    asr_latency_ms = Column(Float, nullable=True)
    language_detection_ms = Column(Float, nullable=True)
    llm_inference_ms = Column(Float, nullable=True)
    tool_execution_ms = Column(Float, nullable=True)
    tts_latency_ms = Column(Float, nullable=True)
    total_latency_ms = Column(Float, nullable=True)

    # Details
    asr_transcript = Column(Text, nullable=True)
    llm_model = Column(String(50), nullable=True)
    tts_model = Column(String(50), nullable=True)
    language = Column(String(5), nullable=True)
    tokens_used = Column(Integer, nullable=True)

    # Metadata
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<PerformanceMetric session={self.session_id} turn={self.turn_number} total={self.total_latency_ms}ms>"
