"""
Agent Tools - Specialized tools for the clinical appointment booking agent
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID
from langchain_core.tools import tool


@tool
async def book_appointment(
    patient_id: str,
    doctor_id: str,
    scheduled_time: str,
    reason: str = "",
    appointment_type: str = "in_person"
) -> Dict[str, Any]:
    """
    Book a new clinical appointment for a patient.
    
    Args:
        patient_id: UUID of the patient
        doctor_id: UUID of the doctor
        scheduled_time: ISO format datetime (e.g., '2024-03-15T10:00:00')
        reason: Reason for the appointment
        appointment_type: Type of appointment (in_person, teleconsult, follow_up, emergency)
    
    Returns:
        Booking confirmation or error with alternative slots
    """
    from app.scheduler import scheduling_engine
    from app.database import async_session_factory

    async with async_session_factory() as db:
        appointment, error, alternatives = await scheduling_engine.book_appointment(
            db=db,
            patient_id=UUID(patient_id),
            doctor_id=UUID(doctor_id),
            scheduled_time=datetime.fromisoformat(scheduled_time),
            reason=reason,
            appointment_type=appointment_type,
        )
        await db.commit()

        if appointment:
            return {
                "success": True,
                "appointment_id": str(appointment.id),
                "doctor_id": doctor_id,
                "scheduled_time": scheduled_time,
                "status": "scheduled",
                "message": f"Appointment booked successfully for {scheduled_time}",
            }
        else:
            return {
                "success": False,
                "error": error,
                "alternative_slots": alternatives,
                "message": f"Could not book: {error}",
            }


@tool
async def reschedule_appointment(
    appointment_id: str,
    new_time: str,
) -> Dict[str, Any]:
    """
    Reschedule an existing appointment to a new time.
    
    Args:
        appointment_id: UUID of the appointment to reschedule
        new_time: New ISO format datetime
    
    Returns:
        New appointment details or error with alternatives
    """
    from app.scheduler import scheduling_engine
    from app.database import async_session_factory

    async with async_session_factory() as db:
        new_appointment, error, alternatives = await scheduling_engine.reschedule_appointment(
            db=db,
            appointment_id=UUID(appointment_id),
            new_time=datetime.fromisoformat(new_time),
        )
        await db.commit()

        if new_appointment:
            return {
                "success": True,
                "new_appointment_id": str(new_appointment.id),
                "new_time": new_time,
                "message": f"Appointment rescheduled to {new_time}",
            }
        else:
            return {
                "success": False,
                "error": error,
                "alternative_slots": alternatives,
            }


@tool
async def cancel_appointment(
    appointment_id: str,
    reason: str = "",
) -> Dict[str, Any]:
    """
    Cancel an existing appointment.
    
    Args:
        appointment_id: UUID of the appointment to cancel
        reason: Reason for cancellation
    
    Returns:
        Cancellation confirmation or error
    """
    from app.scheduler import scheduling_engine
    from app.database import async_session_factory

    async with async_session_factory() as db:
        success, error = await scheduling_engine.cancel_appointment(
            db=db,
            appointment_id=UUID(appointment_id),
            reason=reason,
        )
        await db.commit()

        return {
            "success": success,
            "message": "Appointment cancelled successfully" if success else error,
        }


@tool
async def check_doctor_availability(
    doctor_id: str,
    date: str = "",
    specialization: str = "",
) -> Dict[str, Any]:
    """
    Check doctor availability for a specific date, or find doctors by specialization.
    
    Args:
        doctor_id: UUID of the doctor (provide empty string to search by specialization)
        date: ISO date to check (defaults to today)
        specialization: Search by specialization if doctor_id is not provided
    
    Returns:
        Availability summary with open slots
    """
    from app.scheduler import scheduling_engine
    from app.database import async_session_factory

    async with async_session_factory() as db:
        if doctor_id:
            target_date = datetime.fromisoformat(date) if date else datetime.utcnow()
            result = await scheduling_engine.check_doctor_availability(
                db=db,
                doctor_id=UUID(doctor_id),
                date=target_date,
            )
            return result
        elif specialization:
            doctors = await scheduling_engine.get_doctors_by_specialization(db, specialization)
            return {
                "doctors": [
                    {
                        "id": str(d.id),
                        "name": d.full_name,
                        "specialization": d.specialization,
                        "clinic_location": d.clinic_location,
                        "languages": d.languages,
                    }
                    for d in doctors
                ],
                "count": len(doctors),
            }
        else:
            return {"error": "Please provide either doctor_id or specialization"}


@tool
async def get_patient_history(
    patient_id: str,
) -> Dict[str, Any]:
    """
    Get patient's appointment history and profile information.
    
    Args:
        patient_id: UUID of the patient
    
    Returns:
        Patient context including profile, preferences, and appointment history
    """
    from app.memory import long_term_memory
    from app.database import async_session_factory

    async with async_session_factory() as db:
        context = await long_term_memory.get_patient_context(db, UUID(patient_id))
        if context:
            return context
        else:
            return {"error": "Patient not found", "patient_id": patient_id}


@tool
async def save_patient_preference(
    patient_id: str,
    preferred_doctor_id: str = "",
    language_preference: str = "",
    preferred_clinic_location: str = "",
) -> Dict[str, Any]:
    """
    Save or update patient preferences.
    
    Args:
        patient_id: UUID of the patient
        preferred_doctor_id: UUID of the preferred doctor
        language_preference: Language code (en, hi, ta)
        preferred_clinic_location: Preferred clinic location
    
    Returns:
        Updated preferences confirmation
    """
    from app.memory import long_term_memory
    from app.database import async_session_factory

    async with async_session_factory() as db:
        updates = {}
        if preferred_doctor_id:
            updates["preferred_doctor_id"] = UUID(preferred_doctor_id)
        if language_preference:
            await long_term_memory.update_language_preference(
                db, UUID(patient_id), language_preference
            )
        if preferred_clinic_location:
            updates["preferred_clinic_location"] = preferred_clinic_location

        if updates:
            await long_term_memory.update_patient(db, UUID(patient_id), updates)
        await db.commit()

        return {
            "success": True,
            "message": "Patient preferences updated successfully",
            "updated_fields": list(updates.keys()) + (["language_preference"] if language_preference else []),
        }


@tool
async def schedule_campaign(
    campaign_name: str,
    campaign_type: str,
    patient_ids: List[str],
    scheduled_start: str,
    message_template: str = "",
    target_language: str = "en",
) -> Dict[str, Any]:
    """
    Schedule an outbound campaign (appointment reminders, follow-ups).
    
    Args:
        campaign_name: Name of the campaign
        campaign_type: Type (appointment_reminder, follow_up, health_checkup, custom)
        patient_ids: List of patient UUIDs to contact
        scheduled_start: ISO datetime for campaign start
        message_template: Template for the campaign message
        target_language: Target language code
    
    Returns:
        Campaign creation confirmation
    """
    from app.models.campaign import Campaign, CampaignStatus, CampaignType
    from app.database import async_session_factory

    type_map = {
        "appointment_reminder": CampaignType.APPOINTMENT_REMINDER,
        "follow_up": CampaignType.FOLLOW_UP,
        "health_checkup": CampaignType.HEALTH_CHECKUP,
        "custom": CampaignType.CUSTOM,
    }

    async with async_session_factory() as db:
        campaign = Campaign(
            name=campaign_name,
            campaign_type=type_map.get(campaign_type, CampaignType.CUSTOM),
            status=CampaignStatus.SCHEDULED,
            scheduled_start=datetime.fromisoformat(scheduled_start),
            message_template=message_template,
            target_language=target_language,
            total_calls=len(patient_ids),
        )
        db.add(campaign)
        await db.commit()

        return {
            "success": True,
            "campaign_id": str(campaign.id),
            "campaign_name": campaign_name,
            "total_patients": len(patient_ids),
            "scheduled_start": scheduled_start,
            "message": f"Campaign '{campaign_name}' scheduled with {len(patient_ids)} patients",
        }


# List of all agent tools
AGENT_TOOLS = [
    book_appointment,
    reschedule_appointment,
    cancel_appointment,
    check_doctor_availability,
    get_patient_history,
    save_patient_preference,
    schedule_campaign,
]
