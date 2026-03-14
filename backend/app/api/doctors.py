"""
API Routes - Doctors
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, time as dtime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.doctor import Doctor
from app.schemas import DoctorCreate, DoctorUpdate, DoctorResponse
from app.scheduler import scheduling_engine

router = APIRouter(prefix="/api/doctors", tags=["Doctors"])


@router.get("/", response_model=List[DoctorResponse])
async def list_doctors(
    specialization: Optional[str] = None,
    is_active: Optional[bool] = True,
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List doctors with optional filters."""
    query = select(Doctor).order_by(Doctor.last_name)
    if specialization:
        query = query.where(Doctor.specialization.ilike(f"%{specialization}%"))
    if is_active is not None:
        query = query.where(Doctor.is_active == is_active)
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(doctor_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get doctor by ID."""
    result = await db.execute(select(Doctor).where(Doctor.id == doctor_id))
    doctor = result.scalar_one_or_none()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


@router.post("/", response_model=DoctorResponse, status_code=201)
async def create_doctor(data: DoctorCreate, db: AsyncSession = Depends(get_db)):
    """Create a new doctor profile."""
    doctor = Doctor(
        first_name=data.first_name,
        last_name=data.last_name,
        specialization=data.specialization,
        qualification=data.qualification,
        phone_number=data.phone_number,
        email=data.email,
        clinic_location=data.clinic_location,
        consultation_duration_mins=data.consultation_duration_mins,
        available_days=data.available_days,
        languages=data.languages,
    )
    if data.slot_start_time:
        h, m = map(int, data.slot_start_time.split(":"))
        doctor.slot_start_time = dtime(h, m)
    if data.slot_end_time:
        h, m = map(int, data.slot_end_time.split(":"))
        doctor.slot_end_time = dtime(h, m)

    db.add(doctor)
    await db.flush()
    return doctor


@router.put("/{doctor_id}", response_model=DoctorResponse)
async def update_doctor(
    doctor_id: UUID, data: DoctorUpdate, db: AsyncSession = Depends(get_db)
):
    """Update doctor profile."""
    result = await db.execute(select(Doctor).where(Doctor.id == doctor_id))
    doctor = result.scalar_one_or_none()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "slot_start_time" and value:
            h, m = map(int, value.split(":"))
            setattr(doctor, field, dtime(h, m))
        elif field == "slot_end_time" and value:
            h, m = map(int, value.split(":"))
            setattr(doctor, field, dtime(h, m))
        else:
            setattr(doctor, field, value)

    doctor.updated_at = datetime.utcnow()
    return doctor


@router.get("/{doctor_id}/availability")
async def check_availability(
    doctor_id: UUID,
    date: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Check doctor availability."""
    target_date = datetime.fromisoformat(date) if date else datetime.utcnow()
    return await scheduling_engine.check_doctor_availability(db, doctor_id, target_date)


@router.delete("/{doctor_id}")
async def deactivate_doctor(doctor_id: UUID, db: AsyncSession = Depends(get_db)):
    """Deactivate a doctor."""
    result = await db.execute(select(Doctor).where(Doctor.id == doctor_id))
    doctor = result.scalar_one_or_none()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    doctor.is_active = False
    return {"status": "deactivated", "doctor_id": str(doctor_id)}
