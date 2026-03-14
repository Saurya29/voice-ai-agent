"""
Appointment Model - Clinical appointment records
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class AppointmentStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class AppointmentType(str, enum.Enum):
    IN_PERSON = "in_person"
    TELECONSULT = "teleconsult"
    FOLLOW_UP = "follow_up"
    EMERGENCY = "emergency"


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(UUID(as_uuid=True), ForeignKey("doctors.id"), nullable=False, index=True)

    # Scheduling
    scheduled_time = Column(DateTime, nullable=False, index=True)
    duration_mins = Column(String(10), default="30")
    appointment_type = Column(
        SAEnum(AppointmentType),
        default=AppointmentType.IN_PERSON,
        nullable=False,
    )
    status = Column(
        SAEnum(AppointmentStatus),
        default=AppointmentStatus.SCHEDULED,
        nullable=False,
        index=True,
    )

    # Details
    reason = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    clinic_location = Column(String(255), nullable=True)

    # Tracking
    booked_via = Column(String(50), default="voice_agent")
    call_id = Column(UUID(as_uuid=True), nullable=True)
    rescheduled_from = Column(UUID(as_uuid=True), nullable=True)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    cancelled_at = Column(DateTime, nullable=True)
    cancellation_reason = Column(Text, nullable=True)

    # Relationships
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")

    def __repr__(self):
        return f"<Appointment {self.id} - {self.status.value} at {self.scheduled_time}>"
