"""
API Routes - Appointments
"""
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.appointment import Appointment, AppointmentStatus
from app.schemas import (
    AppointmentCreate, AppointmentUpdate, AppointmentResponse, SlotResponse,
)
from app.scheduler import scheduling_engine

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


@router.get("/", response_model=List[AppointmentResponse])
async def list_appointments(
    status: Optional[str] = None,
    patient_id: Optional[UUID] = None,
    doctor_id: Optional[UUID] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List appointments with filters."""
    query = select(Appointment).order_by(Appointment.scheduled_time.desc())

    if status:
        query = query.where(Appointment.status == AppointmentStatus(status))
    if patient_id:
        query = query.where(Appointment.patient_id == patient_id)
    if doctor_id:
        query = query.where(Appointment.doctor_id == doctor_id)
    if date_from:
        query = query.where(Appointment.scheduled_time >= date_from)
    if date_to:
        query = query.where(Appointment.scheduled_time <= date_to)

    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(appointment_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get appointment by ID."""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment


@router.post("/", response_model=AppointmentResponse, status_code=201)
async def create_appointment(data: AppointmentCreate, db: AsyncSession = Depends(get_db)):
    """Book a new appointment."""
    appointment, error, alternatives = await scheduling_engine.book_appointment(
        db=db,
        patient_id=data.patient_id,
        doctor_id=data.doctor_id,
        scheduled_time=data.scheduled_time,
        reason=data.reason,
        appointment_type=data.appointment_type,
        duration_mins=int(data.duration_mins),
    )

    if not appointment:
        raise HTTPException(
            status_code=409,
            detail={"error": error, "alternative_slots": alternatives},
        )

    return appointment


@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: UUID,
    data: AppointmentUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update appointment details."""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if data.scheduled_time:
        new_appt, error, alts = await scheduling_engine.reschedule_appointment(
            db, appointment_id, data.scheduled_time
        )
        if not new_appt:
            raise HTTPException(status_code=409, detail={"error": error, "alternatives": alts})
        return new_appt

    if data.status:
        appointment.status = AppointmentStatus(data.status)
    if data.reason:
        appointment.reason = data.reason
    if data.notes:
        appointment.notes = data.notes
    appointment.updated_at = datetime.utcnow()

    return appointment


@router.delete("/{appointment_id}")
async def cancel_appointment(
    appointment_id: UUID,
    reason: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Cancel an appointment."""
    success, error = await scheduling_engine.cancel_appointment(db, appointment_id, reason)
    if not success:
        raise HTTPException(status_code=400, detail=error)
    return {"status": "cancelled", "appointment_id": str(appointment_id)}


@router.get("/slots/{doctor_id}")
async def get_available_slots(
    doctor_id: UUID,
    date: str = Query(..., description="ISO date (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
):
    """Get available slots for a doctor on a given date."""
    target_date = datetime.fromisoformat(date)
    slots = await scheduling_engine.get_available_slots(db, doctor_id, target_date)
    return {"doctor_id": str(doctor_id), "date": date, "slots": slots}


@router.get("/stats/summary")
async def appointment_stats(db: AsyncSession = Depends(get_db)):
    """Get appointment statistics."""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    total = await db.execute(select(func.count(Appointment.id)))
    today_count = await db.execute(
        select(func.count(Appointment.id)).where(Appointment.scheduled_time >= today)
    )

    status_result = await db.execute(
        select(Appointment.status, func.count(Appointment.id)).group_by(Appointment.status)
    )

    return {
        "total": total.scalar() or 0,
        "today": today_count.scalar() or 0,
        "by_status": {
            row[0].value if row[0] else "unknown": row[1]
            for row in status_result.all()
        },
    }
