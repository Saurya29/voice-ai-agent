"""
API Routes - Monitoring and System Logs
"""
from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.call_log import CallLog, PerformanceMetric
from app.schemas import CallLogResponse, PerformanceMetricResponse, LatencyStatsResponse, DashboardStats
from app.monitoring import latency_monitor

router = APIRouter(prefix="/api/monitoring", tags=["Monitoring"])


@router.get("/dashboard", response_model=DashboardStats)
async def dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard overview statistics."""
    return await latency_monitor.get_dashboard_stats(db)


@router.get("/latency")
async def latency_stats(
    period_hours: int = Query(24, le=720),
    db: AsyncSession = Depends(get_db),
):
    """Get aggregated latency statistics."""
    return await latency_monitor.get_latency_stats(db, period_hours)


@router.get("/metrics", response_model=List[PerformanceMetricResponse])
async def recent_metrics(
    limit: int = Query(100, le=500),
    session_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get recent performance metrics."""
    if session_id:
        return await latency_monitor.get_session_metrics(db, session_id)
    return await latency_monitor.get_recent_metrics(db, limit)


@router.get("/calls", response_model=List[CallLogResponse])
async def call_logs(
    limit: int = Query(50, le=200),
    direction: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get call logs."""
    query = select(CallLog).order_by(CallLog.started_at.desc()).limit(limit)
    if direction:
        query = query.where(CallLog.direction == direction)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/calls/{session_id}", response_model=CallLogResponse)
async def get_call_log(session_id: str, db: AsyncSession = Depends(get_db)):
    """Get call log by session ID."""
    result = await db.execute(
        select(CallLog).where(CallLog.session_id == session_id)
    )
    call = result.scalar_one_or_none()
    if not call:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Call log not found")
    return call
