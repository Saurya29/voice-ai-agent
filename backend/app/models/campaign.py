"""
Campaign Models - Outbound campaign management
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Enum as SAEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CampaignType(str, enum.Enum):
    APPOINTMENT_REMINDER = "appointment_reminder"
    FOLLOW_UP = "follow_up"
    HEALTH_CHECKUP = "health_checkup"
    CUSTOM = "custom"


class CallOutcome(str, enum.Enum):
    ANSWERED = "answered"
    NO_ANSWER = "no_answer"
    BUSY = "busy"
    VOICEMAIL = "voicemail"
    CONFIRMED = "confirmed"
    RESCHEDULED = "rescheduled"
    CANCELLED = "cancelled"
    FAILED = "failed"


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    campaign_type = Column(SAEnum(CampaignType), nullable=False)
    status = Column(SAEnum(CampaignStatus), default=CampaignStatus.DRAFT, nullable=False)

    # Scheduling
    scheduled_start = Column(DateTime, nullable=True)
    scheduled_end = Column(DateTime, nullable=True)
    actual_start = Column(DateTime, nullable=True)
    actual_end = Column(DateTime, nullable=True)

    # Configuration
    message_template = Column(Text, nullable=True)
    target_language = Column(String(5), default="en")
    max_retries = Column(Integer, default=3)
    retry_interval_mins = Column(Integer, default=60)

    # Stats
    total_calls = Column(Integer, default=0)
    completed_calls = Column(Integer, default=0)
    successful_calls = Column(Integer, default=0)

    # Metadata
    created_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    calls = relationship("CampaignCall", back_populates="campaign", lazy="selectin")

    def __repr__(self):
        return f"<Campaign {self.name} ({self.status.value})>"


class CampaignCall(Base):
    __tablename__ = "campaign_calls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    appointment_id = Column(UUID(as_uuid=True), nullable=True)

    # Call details
    phone_number = Column(String(20), nullable=False)
    outcome = Column(SAEnum(CallOutcome), nullable=True)
    attempt_count = Column(Integer, default=0)
    duration_seconds = Column(Integer, nullable=True)

    # Response
    patient_response = Column(Text, nullable=True)
    action_taken = Column(String(100), nullable=True)

    # Timing
    scheduled_at = Column(DateTime, nullable=True)
    called_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    campaign = relationship("Campaign", back_populates="calls")

    def __repr__(self):
        return f"<CampaignCall {self.id} - {self.outcome}>"
