"""
Long-term Memory - PostgreSQL-backed patient profiles and preferences
"""
from typing import Optional, Dict, Any, List
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.patient import Patient, LanguagePreference
from app.models.appointment import Appointment, AppointmentStatus


class LongTermMemory:
    """
    Persistent patient memory backed by PostgreSQL.
    
    Stores:
    - Patient profile and demographics
    - Preferred doctor
    - Language preference
    - Appointment history
    - Medical notes and preferences
    """

    async def get_patient_by_phone(self, db: AsyncSession, phone_number: str) -> Optional[Patient]:
        """Look up patient by phone number for returning callers."""
        result = await db.execute(
            select(Patient).where(Patient.phone_number == phone_number)
        )
        return result.scalar_one_or_none()

    async def get_patient_by_id(self, db: AsyncSession, patient_id: UUID) -> Optional[Patient]:
        """Get patient by ID."""
        result = await db.execute(
            select(Patient).where(Patient.id == patient_id)
        )
        return result.scalar_one_or_none()

    async def create_patient(self, db: AsyncSession, patient_data: Dict[str, Any]) -> Patient:
        """Create a new patient record."""
        patient = Patient(**patient_data)
        db.add(patient)
        await db.flush()
        return patient

    async def update_patient(self, db: AsyncSession, patient_id: UUID,
                             updates: Dict[str, Any]) -> Optional[Patient]:
        """Update patient record."""
        patient = await self.get_patient_by_id(db, patient_id)
        if not patient:
            return None
        for key, value in updates.items():
            if hasattr(patient, key):
                setattr(patient, key, value)
        patient.updated_at = datetime.utcnow()
        await db.flush()
        return patient

    async def update_language_preference(self, db: AsyncSession, patient_id: UUID,
                                          language: str) -> Optional[Patient]:
        """Persist detected language preference."""
        lang_map = {"en": LanguagePreference.ENGLISH, "hi": LanguagePreference.HINDI, "ta": LanguagePreference.TAMIL}
        lang_enum = lang_map.get(language, LanguagePreference.ENGLISH)
        return await self.update_patient(db, patient_id, {"language_preference": lang_enum})

    async def set_preferred_doctor(self, db: AsyncSession, patient_id: UUID,
                                   doctor_id: UUID) -> Optional[Patient]:
        """Save patient's preferred doctor."""
        return await self.update_patient(db, patient_id, {"preferred_doctor_id": doctor_id})

    async def get_appointment_history(self, db: AsyncSession, patient_id: UUID,
                                       limit: int = 10) -> List[Appointment]:
        """Get patient's recent appointment history."""
        result = await db.execute(
            select(Appointment)
            .where(Appointment.patient_id == patient_id)
            .order_by(Appointment.scheduled_time.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_upcoming_appointments(self, db: AsyncSession, patient_id: UUID) -> List[Appointment]:
        """Get patient's upcoming appointments."""
        result = await db.execute(
            select(Appointment)
            .where(
                Appointment.patient_id == patient_id,
                Appointment.scheduled_time > datetime.utcnow(),
                Appointment.status.in_([
                    AppointmentStatus.SCHEDULED,
                    AppointmentStatus.CONFIRMED,
                ])
            )
            .order_by(Appointment.scheduled_time.asc())
        )
        return result.scalars().all()

    async def get_patient_context(self, db: AsyncSession, patient_id: UUID) -> Dict[str, Any]:
        """
        Build comprehensive patient context for the AI agent.
        Combines profile, preferences, and history.
        """
        patient = await self.get_patient_by_id(db, patient_id)
        if not patient:
            return {}

        upcoming = await self.get_upcoming_appointments(db, patient_id)
        history = await self.get_appointment_history(db, patient_id, limit=5)

        return {
            "patient_id": str(patient.id),
            "name": f"{patient.first_name} {patient.last_name}",
            "phone": patient.phone_number,
            "language": patient.language_preference.value if patient.language_preference else "en",
            "preferred_doctor_id": str(patient.preferred_doctor_id) if patient.preferred_doctor_id else None,
            "preferred_clinic": patient.preferred_clinic_location,
            "medical_notes": patient.medical_notes,
            "upcoming_appointments": [
                {
                    "id": str(a.id),
                    "doctor_id": str(a.doctor_id),
                    "time": a.scheduled_time.isoformat(),
                    "status": a.status.value,
                    "type": a.appointment_type.value,
                }
                for a in upcoming
            ],
            "recent_history": [
                {
                    "id": str(a.id),
                    "doctor_id": str(a.doctor_id),
                    "time": a.scheduled_time.isoformat(),
                    "status": a.status.value,
                }
                for a in history
            ],
        }

    async def record_interaction(self, db: AsyncSession, patient_id: UUID):
        """Update last interaction timestamp."""
        await self.update_patient(db, patient_id, {
            "last_interaction_at": datetime.utcnow()
        })


# Singleton instance
long_term_memory = LongTermMemory()
