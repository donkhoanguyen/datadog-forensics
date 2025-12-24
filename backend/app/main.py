"""FastAPI application entry point."""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ddtrace import patch_all, tracer

from app.config import settings
from app.api.routes import router
from app.database import init_db

# Initialize Datadog tracing
patch_all()
tracer.configure(
    hostname=settings.dd_agent_host,
    port=settings.dd_agent_port,
)
# Set service and env via environment variables or tags
import os
os.environ.setdefault("DD_SERVICE", settings.datadog_service_name)
os.environ.setdefault("DD_ENV", settings.datadog_env)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="AI Decision Forensics API - Decision-first observability for AI systems"
)

# CORS middleware
# For development, allow all origins. In production, configure specific origins.
import os
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if "*" not in allowed_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "AI Decision Forensics API",
        "version": settings.api_version,
        "status": "healthy"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

