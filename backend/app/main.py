"""
Voice AI Agent - FastAPI Application Entry Point
"""
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import get_settings
from app.database import init_db
from app.memory.session_memory import session_memory
import structlog

logger = structlog.get_logger()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown events."""
    # Startup
    logger.info("application_starting", app_name=settings.APP_NAME, env=settings.APP_ENV)

    # Initialize database
    await init_db()
    logger.info("database_initialized")

    # Initialize Redis session memory
    try:
        await session_memory.connect()
        logger.info("redis_connected")
    except Exception as e:
        logger.warning("redis_connection_failed", error=str(e))

    # Seed sample data in development
    if settings.APP_ENV == "development":
        try:
            from app.seed import seed_sample_data
            await seed_sample_data()
            logger.info("sample_data_seeded")
        except Exception as e:
            logger.warning("seed_data_failed", error=str(e))

    yield

    # Shutdown
    await session_memory.disconnect()
    logger.info("application_shutdown")


# Create FastAPI app
app = FastAPI(
    title="Voice AI Agent - Clinical Appointment Booking",
    description="Real-time multilingual voice AI agent for clinical appointment management",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request latency middleware
@app.middleware("http")
async def add_latency_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = (time.time() - start_time) * 1000
    response.headers["X-Response-Time-Ms"] = str(round(duration, 2))
    return response


# Include API routers
from app.api.appointments import router as appointments_router
from app.api.doctors import router as doctors_router
from app.api.patients import router as patients_router
from app.api.campaigns import router as campaigns_router
from app.api.voice_ws import router as voice_router
from app.api.monitoring import router as monitoring_router

app.include_router(appointments_router)
app.include_router(doctors_router)
app.include_router(patients_router)
app.include_router(campaigns_router)
app.include_router(voice_router)
app.include_router(monitoring_router)


# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "version": "1.0.0",
    }


# Root
@app.get("/")
async def root():
    return {
        "name": "Voice AI Agent - Clinical Appointment Booking",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
