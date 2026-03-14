"""
Performance Monitoring - Latency tracking and OpenTelemetry integration
"""
import time
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.call_log import PerformanceMetric, CallLog
import structlog

logger = structlog.get_logger()


class LatencyMonitor:
    """
    Tracks and reports latency metrics across the voice pipeline.
    
    Metrics tracked:
    - ASR (speech-to-text) latency
    - Language detection latency
    - LLM inference latency
    - Tool execution latency
    - TTS (text-to-speech) latency
    - End-to-end response latency
    """

    async def record_metric(self, db: AsyncSession, session_id: str, turn_number: int,
                             metrics: Dict[str, Any]) -> PerformanceMetric:
        """Record a pipeline performance metric."""
        metric = PerformanceMetric(
            session_id=session_id,
            turn_number=turn_number,
            asr_latency_ms=metrics.get("asr_latency_ms"),
            language_detection_ms=metrics.get("language_detection_ms"),
            llm_inference_ms=metrics.get("llm_inference_ms"),
            tool_execution_ms=metrics.get("tool_execution_ms"),
            tts_latency_ms=metrics.get("tts_latency_ms"),
            total_latency_ms=metrics.get("total_latency_ms"),
            asr_transcript=metrics.get("asr_transcript"),
            llm_model=metrics.get("llm_model"),
            tts_model=metrics.get("tts_model"),
            language=metrics.get("language"),
            tokens_used=metrics.get("tokens_used"),
        )
        db.add(metric)
        await db.flush()
        return metric

    async def get_latency_stats(self, db: AsyncSession,
                                 period_hours: int = 24) -> Dict[str, Any]:
        """Get aggregated latency statistics."""
        cutoff = datetime.utcnow() - timedelta(hours=period_hours)

        result = await db.execute(
            select(
                func.avg(PerformanceMetric.total_latency_ms).label("avg_total"),
                func.avg(PerformanceMetric.asr_latency_ms).label("avg_asr"),
                func.avg(PerformanceMetric.llm_inference_ms).label("avg_llm"),
                func.avg(PerformanceMetric.tts_latency_ms).label("avg_tts"),
                func.count(PerformanceMetric.id).label("count"),
                func.percentile_cont(0.95).within_group(
                    PerformanceMetric.total_latency_ms
                ).label("p95_total"),
            ).where(PerformanceMetric.recorded_at >= cutoff)
        )
        row = result.one()

        return {
            "avg_total_latency_ms": round(float(row.avg_total or 0), 2),
            "avg_asr_latency_ms": round(float(row.avg_asr or 0), 2),
            "avg_llm_latency_ms": round(float(row.avg_llm or 0), 2),
            "avg_tts_latency_ms": round(float(row.avg_tts or 0), 2),
            "p95_total_latency_ms": round(float(row.p95_total or 0), 2),
            "total_measurements": row.count,
            "period": f"last_{period_hours}h",
        }

    async def get_recent_metrics(self, db: AsyncSession,
                                  limit: int = 100) -> List[PerformanceMetric]:
        """Get recent performance metrics."""
        result = await db.execute(
            select(PerformanceMetric)
            .order_by(PerformanceMetric.recorded_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_session_metrics(self, db: AsyncSession,
                                   session_id: str) -> List[PerformanceMetric]:
        """Get all metrics for a specific session."""
        result = await db.execute(
            select(PerformanceMetric)
            .where(PerformanceMetric.session_id == session_id)
            .order_by(PerformanceMetric.turn_number)
        )
        return result.scalars().all()

    async def get_dashboard_stats(self, db: AsyncSession) -> Dict[str, Any]:
        """Get dashboard-level statistics."""
        now = datetime.utcnow()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        # Today's call count
        calls_today = await db.execute(
            select(func.count(CallLog.id)).where(CallLog.started_at >= today_start)
        )
        total_calls_today = calls_today.scalar() or 0

        # Average latency
        latency_stats = await self.get_latency_stats(db, period_hours=24)

        # Total patients
        from app.models.patient import Patient
        patients_count = await db.execute(select(func.count(Patient.id)))
        total_patients = patients_count.scalar() or 0

        # Today's appointments
        from app.models.appointment import Appointment, AppointmentStatus
        appts_today = await db.execute(
            select(func.count(Appointment.id)).where(
                Appointment.scheduled_time >= today_start,
                Appointment.scheduled_time < today_start + timedelta(days=1),
            )
        )
        appointments_today = appts_today.scalar() or 0

        # Total appointments
        total_appts = await db.execute(select(func.count(Appointment.id)))
        total_appointments = total_appts.scalar() or 0

        # Active campaigns
        from app.models.campaign import Campaign, CampaignStatus
        active_camps = await db.execute(
            select(func.count(Campaign.id)).where(
                Campaign.status.in_([CampaignStatus.RUNNING, CampaignStatus.SCHEDULED])
            )
        )
        active_campaigns = active_camps.scalar() or 0

        # Language distribution
        lang_result = await db.execute(
            select(CallLog.language_detected, func.count(CallLog.id))
            .group_by(CallLog.language_detected)
        )
        language_dist = {row[0]: row[1] for row in lang_result.all()}

        # Appointment status distribution
        status_result = await db.execute(
            select(Appointment.status, func.count(Appointment.id))
            .group_by(Appointment.status)
        )
        status_dist = {row[0].value if row[0] else "unknown": row[1] for row in status_result.all()}

        return {
            "total_patients": total_patients,
            "total_appointments": total_appointments,
            "appointments_today": appointments_today,
            "active_campaigns": active_campaigns,
            "total_calls_today": total_calls_today,
            "avg_latency_ms": latency_stats["avg_total_latency_ms"],
            "language_distribution": language_dist,
            "appointment_status_distribution": status_dist,
        }


# Singleton instance
latency_monitor = LatencyMonitor()
