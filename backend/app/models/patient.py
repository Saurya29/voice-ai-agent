"""
Patient Model - Long-term patient records and preferences
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class LanguagePreference(str, enum.Enum):
    ENGLISH = "en"
    HINDI = "hi"
    TAMIL = "ta"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone_number = Column(String(20), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False, default="")
    email = Column(String(255), nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    gender = Column(String(10), nullable=True)

    # Preferences
    language_preference = Column(
        SAEnum(LanguagePreference),
        default=LanguagePreference.ENGLISH,
        nullable=False,
    )
    preferred_doctor_id = Column(UUID(as_uuid=True), nullable=True)
    preferred_clinic_location = Column(String(255), nullable=True)

    # Medical info
    medical_notes = Column(Text, nullable=True)
    allergies = Column(Text, nullable=True)
    insurance_id = Column(String(100), nullable=True)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_interaction_at = Column(DateTime, nullable=True)

    # Relationships
    appointments = relationship("Appointment", back_populates="patient", lazy="selectin")

    def __repr__(self):
        return f"<Patient {self.first_name} {self.last_name} ({self.phone_number})>"
