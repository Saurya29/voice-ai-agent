"""
API Routes - Patients
"""
from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.patient import Patient
from app.schemas import PatientCreate, PatientUpdate, PatientResponse
from app.memory import long_term_memory

router = APIRouter(prefix="/api/patients", tags=["Patients"])


@router.get("/", response_model=List[PatientResponse])
async def list_patients(
    search: Optional[str] = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List patients with optional search."""
    query = select(Patient).order_by(Patient.created_at.desc())
    if search:
        query = query.where(
            Patient.first_name.ilike(f"%{search}%") |
            Patient.last_name.ilike(f"%{search}%") |
            Patient.phone_number.ilike(f"%{search}%")
        )
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(patient_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get patient by ID."""
    patient = await long_term_memory.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/phone/{phone_number}", response_model=PatientResponse)
async def get_patient_by_phone(phone_number: str, db: AsyncSession = Depends(get_db)):
    """Look up patient by phone number."""
    patient = await long_term_memory.get_patient_by_phone(db, phone_number)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.post("/", response_model=PatientResponse, status_code=201)
async def create_patient(data: PatientCreate, db: AsyncSession = Depends(get_db)):
    """Create a new patient."""
    existing = await long_term_memory.get_patient_by_phone(db, data.phone_number)
    if existing:
        raise HTTPException(status_code=409, detail="Patient with this phone number already exists")

    patient = await long_term_memory.create_patient(db, data.model_dump())
    return patient


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: UUID, data: PatientUpdate, db: AsyncSession = Depends(get_db)
):
    """Update patient record."""
    patient = await long_term_memory.update_patient(
        db, patient_id, data.model_dump(exclude_unset=True)
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/{patient_id}/context")
async def get_patient_context(patient_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get full patient context for AI agent."""
    context = await long_term_memory.get_patient_context(db, patient_id)
    if not context:
        raise HTTPException(status_code=404, detail="Patient not found")
    return context


@router.get("/{patient_id}/appointments")
async def get_patient_appointments(patient_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get patient's appointment history."""
    history = await long_term_memory.get_appointment_history(db, patient_id)
    upcoming = await long_term_memory.get_upcoming_appointments(db, patient_id)
    return {
        "upcoming": [
            {
                "id": str(a.id),
                "doctor_id": str(a.doctor_id),
                "scheduled_time": a.scheduled_time.isoformat(),
                "status": a.status.value,
                "type": a.appointment_type.value,
            }
            for a in upcoming
        ],
        "history": [
            {
                "id": str(a.id),
                "doctor_id": str(a.doctor_id),
                "scheduled_time": a.scheduled_time.isoformat(),
                "status": a.status.value,
            }
            for a in history
        ],
    }
