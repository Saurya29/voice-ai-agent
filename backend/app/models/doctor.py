"""
Doctor Model - Doctor profiles and specializations
"""
import uuid
from datetime import datetime, time
from sqlalchemy import Column, String, DateTime, Boolean, Time, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from app.database import Base


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    specialization = Column(String(100), nullable=False, index=True)
    qualification = Column(String(255), nullable=True)
    registration_number = Column(String(50), unique=True, nullable=True)

    # Contact
    phone_number = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)

    # Availability
    clinic_location = Column(String(255), nullable=False)
    consultation_duration_mins = Column(String(10), default="30")
    available_days = Column(JSON, default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
    slot_start_time = Column(Time, default=time(9, 0))
    slot_end_time = Column(Time, default=time(17, 0))
    is_active = Column(Boolean, default=True, nullable=False)

    # Languages spoken
    languages = Column(JSON, default=["en"])

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    appointments = relationship("Appointment", back_populates="doctor", lazy="selectin")

    @property
    def full_name(self) -> str:
        return f"Dr. {self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Doctor {self.full_name} ({self.specialization})>"
