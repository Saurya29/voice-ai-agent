"""
Campaign Tasks - Celery task definitions for outbound campaigns
"""
import json
from datetime import datetime, timedelta
from uuid import UUID
from app.campaigns.celery_app import app
from app.database import sync_session_factory
from app.models.campaign import Campaign, CampaignStatus, CampaignCall, CallOutcome
from app.models.appointment import Appointment, AppointmentStatus
from app.models.patient import Patient
from sqlalchemy import select
import structlog

logger = structlog.get_logger()


@app.task(name="app.campaigns.tasks.check_scheduled_campaigns")
def check_scheduled_campaigns():
    """
    Periodic task: Check for campaigns that should start running.
    Enqueues individual call tasks for each patient in the campaign.
    """
    with sync_session_factory() as db:
        now = datetime.utcnow()
        # Find scheduled campaigns that should have started
        campaigns = db.query(Campaign).filter(
            Campaign.status == CampaignStatus.SCHEDULED,
            Campaign.scheduled_start <= now,
        ).all()

        for campaign in campaigns:
            campaign.status = CampaignStatus.RUNNING
            campaign.actual_start = now

            # Get campaign calls
            calls = db.query(CampaignCall).filter(
                CampaignCall.campaign_id == campaign.id
            ).all()

            for call in calls:
                execute_campaign_call.delay(
                    str(campaign.id),
                    str(call.id),
                    str(call.patient_id),
                    call.phone_number,
                    campaign.message_template or "",
                    campaign.target_language or "en",
                )

            logger.info("campaign_started", campaign_id=str(campaign.id),
                       total_calls=len(calls))

        if campaigns:
            db.commit()


@app.task(
    name="app.campaigns.tasks.execute_campaign_call",
    bind=True,
    max_retries=3,
    default_retry_delay=300,
)
def execute_campaign_call(self, campaign_id: str, call_id: str, patient_id: str,
                          phone_number: str, message_template: str, language: str):
    """
    Execute a single outbound campaign call.
    """
    with sync_session_factory() as db:
        call = db.query(CampaignCall).filter(CampaignCall.id == UUID(call_id)).first()

        if not call:
            logger.error("campaign_call_not_found", call_id=call_id)
            return

        call.attempt_count += 1
        call.called_at = datetime.utcnow()

        try:
            logger.info(
                "campaign_call_executing",
                call_id=call_id,
                phone_number=phone_number,
                attempt=call.attempt_count,
                language=language,
            )

            # In production, replace with actual telephony integration
            call.outcome = CallOutcome.ANSWERED
            call.completed_at = datetime.utcnow()
            call.duration_seconds = 0
            call.action_taken = "message_delivered"

            # Update campaign stats
            campaign = db.query(Campaign).filter(Campaign.id == UUID(campaign_id)).first()
            if campaign:
                campaign.completed_calls += 1
                if call.outcome == CallOutcome.ANSWERED:
                    campaign.successful_calls += 1

            db.commit()

            logger.info("campaign_call_completed", call_id=call_id,
                      outcome=call.outcome.value)

        except Exception as e:
            call.outcome = CallOutcome.FAILED
            call.completed_at = datetime.utcnow()
            db.commit()

            logger.error("campaign_call_failed", call_id=call_id, error=str(e))

            # Retry if under max retries
            if call.attempt_count < 3:
                raise self.retry(exc=e)


@app.task(name="app.campaigns.tasks.send_appointment_reminders")
def send_appointment_reminders():
    """
    Periodic task: Send reminders for appointments in the next 24 hours.
    """
    with sync_session_factory() as db:
        now = datetime.utcnow()
        tomorrow = now + timedelta(hours=24)

        appointments = db.query(Appointment).join(
            Patient, Appointment.patient_id == Patient.id
        ).filter(
            Appointment.scheduled_time >= now,
            Appointment.scheduled_time <= tomorrow,
            Appointment.status.in_([
                AppointmentStatus.SCHEDULED,
                AppointmentStatus.CONFIRMED,
            ]),
        ).all()

        for appt in appointments:
            logger.info(
                "appointment_reminder_queued",
                appointment_id=str(appt.id),
                scheduled_time=appt.scheduled_time.isoformat(),
            )


@app.task(name="app.campaigns.tasks.campaign_analytics")
def campaign_analytics(campaign_id: str):
    """Generate analytics for a completed campaign."""
    with sync_session_factory() as db:
        campaign = db.query(Campaign).filter(Campaign.id == UUID(campaign_id)).first()

        if not campaign:
            return

        # Calculate outcome distribution
        calls = db.query(CampaignCall).filter(
            CampaignCall.campaign_id == UUID(campaign_id)
        ).all()

        outcomes = {}
        for call in calls:
            outcome = call.outcome.value if call.outcome else "pending"
            outcomes[outcome] = outcomes.get(outcome, 0) + 1

        # Mark campaign as completed if all calls are done
        pending = sum(1 for c in calls if not c.outcome)
        if pending == 0 and campaign.status == CampaignStatus.RUNNING:
            campaign.status = CampaignStatus.COMPLETED
            campaign.actual_end = datetime.utcnow()
            db.commit()

        logger.info(
            "campaign_analytics",
            campaign_id=campaign_id,
            outcomes=outcomes,
            completion_rate=f"{campaign.completed_calls}/{campaign.total_calls}",
        )
