"""
Seed Data - Sample data for development and testing
"""
from datetime import datetime, time, timedelta
from uuid import uuid4
from app.database import async_session_factory
from app.models.patient import Patient, LanguagePreference
from app.models.doctor import Doctor
from app.models.appointment import Appointment, AppointmentStatus, AppointmentType
from sqlalchemy import select


async def seed_sample_data():
    """Seed the database with sample data for development."""
    async with async_session_factory() as db:
        # ===== Doctors =====
        existing_doctor = await db.execute(select(Doctor).limit(1))
        if existing_doctor.scalar_one_or_none():
            logger.info("doctors_already_seeded")
            # still need them for patient references if we're seeding patients
            result = await db.execute(select(Doctor))
            doctors = result.scalars().all()
        else:
            doctors = [
                Doctor(
                    id=uuid4(),
                    first_name="Priya",
                    last_name="Sharma",
                    specialization="General Medicine",
                    qualification="MBBS, MD",
                    clinic_location="Apollo Clinic, Connaught Place, Delhi",
                    consultation_duration_mins="30",
                    available_days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                    slot_start_time=time(9, 0),
                    slot_end_time=time(17, 0),
                    languages=["en", "hi"],
                    phone_number="+91-9876543210",
                    email="dr.priya@apolloclinic.com",
                ),
                Doctor(
                    id=uuid4(),
                    first_name="Rajesh",
                    last_name="Kumar",
                    specialization="Cardiology",
                    qualification="MBBS, DM Cardiology",
                    clinic_location="Fortis Hospital, Vasant Kunj, Delhi",
                    consultation_duration_mins="30",
                    available_days=["Monday", "Wednesday", "Friday"],
                    slot_start_time=time(10, 0),
                    slot_end_time=time(16, 0),
                    languages=["en", "hi"],
                    phone_number="+91-9876543211",
                    email="dr.rajesh@fortis.com",
                ),
                Doctor(
                    id=uuid4(),
                    first_name="Lakshmi",
                    last_name="Venkatesh",
                    specialization="Pediatrics",
                    qualification="MBBS, MD Pediatrics",
                    clinic_location="MIOT Hospital, Manapakkam, Chennai",
                    consultation_duration_mins="30",
                    available_days=["Monday", "Tuesday", "Thursday", "Friday", "Saturday"],
                    slot_start_time=time(9, 0),
                    slot_end_time=time(18, 0),
                    languages=["en", "ta"],
                    phone_number="+91-9876543212",
                    email="dr.lakshmi@miot.com",
                ),
            ]
            for doc in doctors:
                db.add(doc)
            await db.flush()
            logger.info("doctors_seeded")

        # ===== Patients =====
        existing_patient = await db.execute(select(Patient).limit(1))
        if existing_patient.scalar_one_or_none():
            logger.info("patients_already_seeded")
            result = await db.execute(select(Patient))
            patients = result.scalars().all()
        else:
            patients = [
                Patient(
                    id=uuid4(),
                    phone_number="+91-9000000001",
                    first_name="Amit",
                    last_name="Singh",
                    email="amit.singh@email.com",
                    language_preference=LanguagePreference.HINDI,
                    preferred_doctor_id=doctors[0].id,
                    preferred_clinic_location="Apollo Clinic, Connaught Place, Delhi",
                ),
                Patient(
                    id=uuid4(),
                    phone_number="+91-9000000002",
                    first_name="Kavitha",
                    last_name="Sundaram",
                    email="kavitha.s@email.com",
                    language_preference=LanguagePreference.TAMIL,
                    preferred_doctor_id=doctors[2].id,
                    preferred_clinic_location="MIOT Hospital, Chennai",
                ),
            ]
            for p in patients:
                db.add(p)
            await db.flush()
            logger.info("patients_seeded")

        # ===== Appointments =====
        existing_appt = await db.execute(select(Appointment).limit(1))
        if existing_appt.scalar_one_or_none():
            logger.info("appointments_already_seeded")
        else:
            now = datetime.utcnow()
            appointments = [
                Appointment(
                    patient_id=patients[0].id,
                    doctor_id=doctors[0].id,
                    scheduled_time=now + timedelta(days=1, hours=2),
                    status=AppointmentStatus.CONFIRMED,
                    appointment_type=AppointmentType.IN_PERSON,
                    reason="Regular checkup",
                    clinic_location=doctors[0].clinic_location,
                ),
            ]
            for appt in appointments:
                db.add(appt)
            logger.info("appointments_seeded")

        await db.commit()
