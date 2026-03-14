"""
Pydantic Schemas - Request/Response models
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from enum import Enum


# ===== Enums =====
class LanguageCode(str, Enum):
    EN = "en"
    HI = "hi"
    TA = "ta"


class AppointmentStatusEnum(str, Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class CampaignStatusEnum(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ===== Patient Schemas =====
class PatientCreate(BaseModel):
    phone_number: str
    first_name: str
    last_name: str = ""
    email: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = None
    language_preference: LanguageCode = LanguageCode.EN


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    language_preference: Optional[LanguageCode] = None
    preferred_doctor_id: Optional[UUID] = None
    preferred_clinic_location: Optional[str] = None
    medical_notes: Optional[str] = None


class PatientResponse(BaseModel):
    id: UUID
    phone_number: str
    first_name: str
    last_name: str
    email: Optional[str]
    language_preference: str
    preferred_doctor_id: Optional[UUID]
    preferred_clinic_location: Optional[str]
    created_at: datetime
    last_interaction_at: Optional[datetime]

    class Config:
        from_attributes = True


# ===== Doctor Schemas =====
class DoctorCreate(BaseModel):
    first_name: str
    last_name: str
    specialization: str
    qualification: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    clinic_location: str
    consultation_duration_mins: str = "30"
    available_days: List[str] = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    slot_start_time: str = "09:00"
    slot_end_time: str = "17:00"
    languages: List[str] = ["en"]


class DoctorUpdate(BaseModel):
    specialization: Optional[str] = None
    clinic_location: Optional[str] = None
    available_days: Optional[List[str]] = None
    slot_start_time: Optional[str] = None
    slot_end_time: Optional[str] = None
    is_active: Optional[bool] = None
    languages: Optional[List[str]] = None


class DoctorResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    specialization: str
    qualification: Optional[str]
    clinic_location: str
    consultation_duration_mins: str
    available_days: List[str]
    slot_start_time: Optional[str]
    slot_end_time: Optional[str]
    is_active: bool
    languages: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Appointment Schemas =====
class AppointmentCreate(BaseModel):
    patient_id: UUID
    doctor_id: UUID
    scheduled_time: datetime
    duration_mins: str = "30"
    appointment_type: str = "in_person"
    reason: Optional[str] = None
    clinic_location: Optional[str] = None


class AppointmentUpdate(BaseModel):
    scheduled_time: Optional[datetime] = None
    status: Optional[AppointmentStatusEnum] = None
    reason: Optional[str] = None
    notes: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: UUID
    patient_id: UUID
    doctor_id: UUID
    scheduled_time: datetime
    duration_mins: str
    appointment_type: str
    status: str
    reason: Optional[str]
    clinic_location: Optional[str]
    booked_via: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SlotResponse(BaseModel):
    start_time: datetime
    end_time: datetime
    is_available: bool


# ===== Campaign Schemas =====
class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    campaign_type: str = "appointment_reminder"
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None
    message_template: Optional[str] = None
    target_language: str = "en"
    max_retries: int = 3
    patient_ids: List[UUID] = []


class CampaignResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    campaign_type: str
    status: str
    scheduled_start: Optional[datetime]
    total_calls: int
    completed_calls: int
    successful_calls: int
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Call Log Schemas =====
class CallLogResponse(BaseModel):
    id: UUID
    session_id: str
    patient_id: Optional[UUID]
    direction: str
    language_detected: str
    duration_seconds: Optional[float]
    transcript: Optional[str]
    agent_reasoning_trace: Optional[list]
    intents_detected: Optional[list]
    tools_used: Optional[list]
    avg_response_latency_ms: Optional[float]
    total_turns: int
    started_at: datetime
    ended_at: Optional[datetime]

    class Config:
        from_attributes = True


# ===== Performance Metric Schemas =====
class PerformanceMetricResponse(BaseModel):
    id: UUID
    session_id: str
    turn_number: int
    asr_latency_ms: Optional[float]
    llm_inference_ms: Optional[float]
    tts_latency_ms: Optional[float]
    total_latency_ms: Optional[float]
    language: Optional[str]
    tokens_used: Optional[int]
    recorded_at: datetime

    class Config:
        from_attributes = True


class LatencyStatsResponse(BaseModel):
    avg_total_latency_ms: float
    avg_asr_latency_ms: float
    avg_llm_latency_ms: float
    avg_tts_latency_ms: float
    p95_total_latency_ms: float
    total_calls: int
    period: str


# ===== Dashboard Schemas =====
class DashboardStats(BaseModel):
    total_patients: int
    total_appointments: int
    appointments_today: int
    active_campaigns: int
    total_calls_today: int
    avg_latency_ms: float
    language_distribution: dict
    appointment_status_distribution: dict
