"""
Appointment Scheduling Engine
Handles slot management, conflict detection, and alternative suggestions.
"""
from datetime import datetime, timedelta, time
from typing import Optional, List, Dict, Any, Tuple
from uuid import UUID
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.doctor import Doctor
from app.models.appointment import Appointment, AppointmentStatus


class SchedulingEngine:
    """
    Production scheduling engine with:
    - Slot-based availability (configurable intervals)
    - Double-booking prevention
    - Past-time booking prevention
    - Unavailable doctor detection
    - Conflict resolution with alternative slot suggestions
    """

    DEFAULT_SLOT_DURATION = 30  # minutes

    async def get_doctor(self, db: AsyncSession, doctor_id: UUID) -> Optional[Doctor]:
        """Get doctor by ID."""
        result = await db.execute(select(Doctor).where(Doctor.id == doctor_id))
        return result.scalar_one_or_none()

    async def get_doctors_by_specialization(self, db: AsyncSession,
                                             specialization: str) -> List[Doctor]:
        """Find doctors by specialization."""
        result = await db.execute(
            select(Doctor).where(
                Doctor.specialization.ilike(f"%{specialization}%"),
                Doctor.is_active == True,
            )
        )
        return result.scalars().all()

    async def get_available_slots(self, db: AsyncSession, doctor_id: UUID,
                                   date: datetime, duration_mins: int = 30) -> List[Dict[str, Any]]:
        """
        Generate available time slots for a doctor on a given date.
        Checks against existing appointments to exclude booked slots.
        """
        doctor = await self.get_doctor(db, doctor_id)
        if not doctor or not doctor.is_active:
            return []

        # Check if the requested day is in doctor's available days
        day_name = date.strftime("%A")
        if day_name not in (doctor.available_days or []):
            return []

        # Get doctor's working hours
        start_time = doctor.slot_start_time or time(9, 0)
        end_time = doctor.slot_end_time or time(17, 0)

        # Generate all possible slots
        slot_start = datetime.combine(date.date(), start_time)
        slot_end_boundary = datetime.combine(date.date(), end_time)

        all_slots = []
        current = slot_start
        while current + timedelta(minutes=duration_mins) <= slot_end_boundary:
            all_slots.append({
                "start_time": current,
                "end_time": current + timedelta(minutes=duration_mins),
            })
            current += timedelta(minutes=duration_mins)

        # Get existing appointments for the day
        day_start = datetime.combine(date.date(), time(0, 0))
        day_end = datetime.combine(date.date(), time(23, 59, 59))

        result = await db.execute(
            select(Appointment).where(
                Appointment.doctor_id == doctor_id,
                Appointment.scheduled_time >= day_start,
                Appointment.scheduled_time <= day_end,
                Appointment.status.in_([
                    AppointmentStatus.SCHEDULED,
                    AppointmentStatus.CONFIRMED,
                ]),
            )
        )
        booked_appointments = result.scalars().all()
        booked_times = {a.scheduled_time for a in booked_appointments}

        # Mark slots as available or booked
        now = datetime.utcnow()
        available_slots = []
        for slot in all_slots:
            is_booked = slot["start_time"] in booked_times
            is_past = slot["start_time"] <= now
            available_slots.append({
                "start_time": slot["start_time"].isoformat(),
                "end_time": slot["end_time"].isoformat(),
                "is_available": not is_booked and not is_past,
            })

        return available_slots

    async def validate_booking(self, db: AsyncSession, doctor_id: UUID,
                                scheduled_time: datetime,
                                duration_mins: int = 30) -> Tuple[bool, str, List[Dict]]:
        """
        Validate a booking request. Returns (is_valid, error_message, alternative_slots).
        
        Checks:
        1. Doctor exists and is active
        2. Not booking in the past
        3. Within doctor's working hours
        4. On an available day
        5. No double-booking conflicts
        """
        alternatives = []

        # Check 1: Doctor exists
        doctor = await self.get_doctor(db, doctor_id)
        if not doctor:
            return False, "Doctor not found.", alternatives
        if not doctor.is_active:
            return False, "This doctor is currently unavailable.", alternatives

        # Check 2: Not in the past
        if scheduled_time <= datetime.utcnow():
            # Suggest next available slots
            alternatives = await self._find_alternatives(db, doctor_id, datetime.utcnow())
            return False, "Cannot book appointments in the past.", alternatives

        # Check 3: Working hours
        start_time = doctor.slot_start_time or time(9, 0)
        end_time = doctor.slot_end_time or time(17, 0)
        slot_time = scheduled_time.time()
        if slot_time < start_time or slot_time >= end_time:
            alternatives = await self._find_alternatives(db, doctor_id, scheduled_time)
            return False, f"Doctor is available only from {start_time} to {end_time}.", alternatives

        # Check 4: Available day
        day_name = scheduled_time.strftime("%A")
        if day_name not in (doctor.available_days or []):
            alternatives = await self._find_alternatives(db, doctor_id, scheduled_time)
            return False, f"Doctor is not available on {day_name}.", alternatives

        # Check 5: Double-booking
        slot_end = scheduled_time + timedelta(minutes=duration_mins)
        result = await db.execute(
            select(Appointment).where(
                Appointment.doctor_id == doctor_id,
                Appointment.status.in_([
                    AppointmentStatus.SCHEDULED,
                    AppointmentStatus.CONFIRMED,
                ]),
                Appointment.scheduled_time < slot_end,
                Appointment.scheduled_time >= scheduled_time - timedelta(minutes=duration_mins - 1),
            )
        )
        conflicts = result.scalars().all()

        if conflicts:
            alternatives = await self._find_alternatives(db, doctor_id, scheduled_time)
            return False, "This time slot is already booked.", alternatives

        return True, "", alternatives

    async def book_appointment(self, db: AsyncSession, patient_id: UUID, doctor_id: UUID,
                                scheduled_time: datetime, reason: Optional[str] = None,
                                appointment_type: str = "in_person",
                                duration_mins: int = 30,
                                call_id: Optional[UUID] = None) -> Tuple[Optional[Appointment], str, List[Dict]]:
        """
        Book an appointment with full validation.
        Returns (appointment, error_message, alternative_slots).
        """
        is_valid, error_msg, alternatives = await self.validate_booking(
            db, doctor_id, scheduled_time, duration_mins
        )

        if not is_valid:
            return None, error_msg, alternatives

        doctor = await self.get_doctor(db, doctor_id)
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            scheduled_time=scheduled_time,
            duration_mins=str(duration_mins),
            appointment_type=appointment_type,
            reason=reason,
            clinic_location=doctor.clinic_location if doctor else None,
            booked_via="voice_agent",
            call_id=call_id,
        )
        db.add(appointment)
        await db.flush()

        return appointment, "", []

    async def reschedule_appointment(self, db: AsyncSession, appointment_id: UUID,
                                      new_time: datetime) -> Tuple[Optional[Appointment], str, List[Dict]]:
        """Reschedule an existing appointment."""
        result = await db.execute(
            select(Appointment).where(Appointment.id == appointment_id)
        )
        appointment = result.scalar_one_or_none()

        if not appointment:
            return None, "Appointment not found.", []

        if appointment.status in [AppointmentStatus.CANCELLED, AppointmentStatus.COMPLETED]:
            return None, f"Cannot reschedule a {appointment.status.value} appointment.", []

        # Validate new time
        is_valid, error_msg, alternatives = await self.validate_booking(
            db, appointment.doctor_id, new_time
        )
        if not is_valid:
            return None, error_msg, alternatives

        # Create new appointment and mark old as rescheduled
        old_time = appointment.scheduled_time
        appointment.status = AppointmentStatus.RESCHEDULED

        new_appointment = Appointment(
            patient_id=appointment.patient_id,
            doctor_id=appointment.doctor_id,
            scheduled_time=new_time,
            duration_mins=appointment.duration_mins,
            appointment_type=appointment.appointment_type,
            reason=appointment.reason,
            clinic_location=appointment.clinic_location,
            booked_via="voice_agent",
            rescheduled_from=appointment.id,
        )
        db.add(new_appointment)
        await db.flush()

        return new_appointment, "", []

    async def cancel_appointment(self, db: AsyncSession, appointment_id: UUID,
                                  reason: Optional[str] = None) -> Tuple[bool, str]:
        """Cancel an appointment."""
        result = await db.execute(
            select(Appointment).where(Appointment.id == appointment_id)
        )
        appointment = result.scalar_one_or_none()

        if not appointment:
            return False, "Appointment not found."

        if appointment.status == AppointmentStatus.CANCELLED:
            return False, "Appointment is already cancelled."

        if appointment.status == AppointmentStatus.COMPLETED:
            return False, "Cannot cancel a completed appointment."

        appointment.status = AppointmentStatus.CANCELLED
        appointment.cancelled_at = datetime.utcnow()
        appointment.cancellation_reason = reason
        await db.flush()

        return True, ""

    async def _find_alternatives(self, db: AsyncSession, doctor_id: UUID,
                                  reference_time: datetime,
                                  count: int = 3) -> List[Dict[str, Any]]:
        """Find nearest alternative available slots."""
        alternatives = []

        # Search up to 7 days ahead
        for day_offset in range(7):
            check_date = reference_time + timedelta(days=day_offset)
            slots = await self.get_available_slots(db, doctor_id, check_date)
            available = [s for s in slots if s["is_available"]]

            for slot in available:
                alternatives.append(slot)
                if len(alternatives) >= count:
                    return alternatives

        return alternatives

    async def check_doctor_availability(self, db: AsyncSession, doctor_id: UUID,
                                         date: Optional[datetime] = None) -> Dict[str, Any]:
        """Check doctor availability summary."""
        doctor = await self.get_doctor(db, doctor_id)
        if not doctor:
            return {"available": False, "error": "Doctor not found"}

        if not doctor.is_active:
            return {"available": False, "error": "Doctor is currently unavailable"}

        target_date = date or datetime.utcnow()
        slots = await self.get_available_slots(db, doctor_id, target_date)
        available_count = sum(1 for s in slots if s["is_available"])

        return {
            "available": available_count > 0,
            "doctor_name": doctor.full_name,
            "specialization": doctor.specialization,
            "clinic_location": doctor.clinic_location,
            "date": target_date.date().isoformat(),
            "total_slots": len(slots),
            "available_slots": available_count,
            "slots": slots,
        }


# Singleton instance
scheduling_engine = SchedulingEngine()
