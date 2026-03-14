"""
Campaign Manager - Campaign CRUD and scheduling logic
"""
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.campaign import Campaign, CampaignCall, CampaignStatus, CampaignType, CallOutcome
from app.models.patient import Patient
import structlog

logger = structlog.get_logger()


class CampaignManager:
    """Manages outbound campaign lifecycle."""

    async def create_campaign(self, db: AsyncSession, campaign_data: Dict[str, Any],
                               patient_ids: List[UUID]) -> Campaign:
        """Create a new campaign and enqueue patient calls."""
        type_map = {
            "appointment_reminder": CampaignType.APPOINTMENT_REMINDER,
            "follow_up": CampaignType.FOLLOW_UP,
            "health_checkup": CampaignType.HEALTH_CHECKUP,
            "custom": CampaignType.CUSTOM,
        }

        campaign = Campaign(
            name=campaign_data["name"],
            description=campaign_data.get("description"),
            campaign_type=type_map.get(campaign_data.get("campaign_type", "custom"), CampaignType.CUSTOM),
            status=CampaignStatus.DRAFT,
            scheduled_start=campaign_data.get("scheduled_start"),
            scheduled_end=campaign_data.get("scheduled_end"),
            message_template=campaign_data.get("message_template"),
            target_language=campaign_data.get("target_language", "en"),
            max_retries=campaign_data.get("max_retries", 3),
            total_calls=len(patient_ids),
            created_by=campaign_data.get("created_by"),
        )
        db.add(campaign)
        await db.flush()

        # Create campaign calls for each patient
        for pid in patient_ids:
            patient_result = await db.execute(
                select(Patient).where(Patient.id == pid)
            )
            patient = patient_result.scalar_one_or_none()
            if patient:
                call = CampaignCall(
                    campaign_id=campaign.id,
                    patient_id=pid,
                    phone_number=patient.phone_number,
                    scheduled_at=campaign_data.get("scheduled_start"),
                )
                db.add(call)

        await db.flush()
        logger.info("campaign_created", campaign_id=str(campaign.id), patients=len(patient_ids))
        return campaign

    async def get_campaign(self, db: AsyncSession, campaign_id: UUID) -> Optional[Campaign]:
        """Get campaign by ID."""
        result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
        return result.scalar_one_or_none()

    async def list_campaigns(self, db: AsyncSession, status: Optional[str] = None,
                              limit: int = 50, offset: int = 0) -> List[Campaign]:
        """List campaigns with optional status filter."""
        query = select(Campaign).order_by(Campaign.created_at.desc()).limit(limit).offset(offset)
        if status:
            query = query.where(Campaign.status == CampaignStatus(status))
        result = await db.execute(query)
        return result.scalars().all()

    async def start_campaign(self, db: AsyncSession, campaign_id: UUID) -> Optional[Campaign]:
        """Schedule a campaign to start."""
        campaign = await self.get_campaign(db, campaign_id)
        if not campaign:
            return None

        if campaign.status not in [CampaignStatus.DRAFT, CampaignStatus.PAUSED]:
            return campaign

        campaign.status = CampaignStatus.SCHEDULED
        if not campaign.scheduled_start:
            campaign.scheduled_start = datetime.utcnow()
        await db.flush()
        return campaign

    async def pause_campaign(self, db: AsyncSession, campaign_id: UUID) -> Optional[Campaign]:
        """Pause a running campaign."""
        campaign = await self.get_campaign(db, campaign_id)
        if campaign and campaign.status == CampaignStatus.RUNNING:
            campaign.status = CampaignStatus.PAUSED
            await db.flush()
        return campaign

    async def cancel_campaign(self, db: AsyncSession, campaign_id: UUID) -> Optional[Campaign]:
        """Cancel a campaign."""
        campaign = await self.get_campaign(db, campaign_id)
        if campaign and campaign.status in [
            CampaignStatus.DRAFT, CampaignStatus.SCHEDULED,
            CampaignStatus.RUNNING, CampaignStatus.PAUSED
        ]:
            campaign.status = CampaignStatus.CANCELLED
            await db.flush()
        return campaign

    async def get_campaign_analytics(self, db: AsyncSession, campaign_id: UUID) -> Dict[str, Any]:
        """Get campaign analytics."""
        campaign = await self.get_campaign(db, campaign_id)
        if not campaign:
            return {}

        calls_result = await db.execute(
            select(CampaignCall).where(CampaignCall.campaign_id == campaign_id)
        )
        calls = calls_result.scalars().all()

        outcomes = {}
        total_duration = 0
        for call in calls:
            outcome = call.outcome.value if call.outcome else "pending"
            outcomes[outcome] = outcomes.get(outcome, 0) + 1
            total_duration += call.duration_seconds or 0

        return {
            "campaign_id": str(campaign.id),
            "name": campaign.name,
            "status": campaign.status.value,
            "total_calls": campaign.total_calls,
            "completed_calls": campaign.completed_calls,
            "successful_calls": campaign.successful_calls,
            "completion_rate": round(campaign.completed_calls / max(campaign.total_calls, 1) * 100, 1),
            "success_rate": round(campaign.successful_calls / max(campaign.completed_calls, 1) * 100, 1),
            "outcome_distribution": outcomes,
            "total_duration_seconds": total_duration,
            "avg_call_duration": round(total_duration / max(campaign.completed_calls, 1), 1),
        }


# Singleton instance
campaign_manager = CampaignManager()
