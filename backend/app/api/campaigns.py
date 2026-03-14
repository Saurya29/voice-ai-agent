"""
API Routes - Campaigns
"""
from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.campaign import Campaign
from app.schemas import CampaignCreate, CampaignResponse
from app.campaigns import campaign_manager

router = APIRouter(prefix="/api/campaigns", tags=["Campaigns"])


@router.get("/", response_model=List[CampaignResponse])
async def list_campaigns(
    status: Optional[str] = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List campaigns."""
    return await campaign_manager.list_campaigns(db, status, limit, offset)


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get campaign by ID."""
    campaign = await campaign_manager.get_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.post("/", response_model=CampaignResponse, status_code=201)
async def create_campaign(data: CampaignCreate, db: AsyncSession = Depends(get_db)):
    """Create a new outbound campaign."""
    campaign = await campaign_manager.create_campaign(
        db,
        data.model_dump(exclude={"patient_ids"}),
        data.patient_ids,
    )
    return campaign


@router.post("/{campaign_id}/start", response_model=CampaignResponse)
async def start_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Start/schedule a campaign."""
    campaign = await campaign_manager.start_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.post("/{campaign_id}/pause", response_model=CampaignResponse)
async def pause_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Pause a running campaign."""
    campaign = await campaign_manager.pause_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.post("/{campaign_id}/cancel", response_model=CampaignResponse)
async def cancel_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Cancel a campaign."""
    campaign = await campaign_manager.cancel_campaign(db, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.get("/{campaign_id}/analytics")
async def campaign_analytics(campaign_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get campaign analytics."""
    analytics = await campaign_manager.get_campaign_analytics(db, campaign_id)
    if not analytics:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return analytics
