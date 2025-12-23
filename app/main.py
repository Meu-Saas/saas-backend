from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import db
from app.core.config import settings
from app.core.middleware import RequestIdMiddleware, RateLimitMiddleware
from app.api.v1 import router as v1_router
from app.routers import auth, accounts, meetings, opportunities
import logging

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting up {settings.APP_NAME} v{settings.APP_VERSION}...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    await db.connect()
    yield
    logger.info(f"Shutting down {settings.APP_NAME}...")
    await db.disconnect()


app = FastAPI(
    title=settings.APP_NAME,
    description="Key Account Management CRM with AI-powered meeting insights - Multi-tenant SaaS",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG or settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.DEBUG or settings.ENVIRONMENT != "production" else None
)

# CORS middleware must be added LAST so it's executed FIRST
# This ensures preflight OPTIONS requests are handled correctly
logger.info(f"Configuring CORS with origins: {settings.cors_origins_list}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.add_middleware(RateLimitMiddleware)
app.add_middleware(RequestIdMiddleware)

app.include_router(v1_router)

app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(meetings.router)
app.include_router(opportunities.router)

@app.get("/healthz")
async def healthz():
    """Health check with database connectivity test"""
    from app.core.config import settings
    from app.services.ai_meeting_service import ai_meeting_service
    
    try:
        async with db.acquire() as conn:
            await conn.fetchval("SELECT 1")
            table_exists = await conn.fetchval(
                "SELECT to_regclass('public.users') IS NOT NULL"
            )
        
        ai_enabled = ai_meeting_service.client is not None
        ai_key_configured = bool(settings.OPENAI_API_KEY)
        
        return {
            "status": "ok",
            "database": "connected",
            "migrations": "applied" if table_exists else "pending",
            "ai_enabled": ai_enabled,
            "ai_key_configured": ai_key_configured
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "degraded",
            "database": "disconnected",
            "error": str(e)
        }

@app.get("/")
async def root():
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": "/docs"
    }


@app.get("/livez")
async def livez():
    return {"status": "ok"}


@app.get("/debug/cors")
async def debug_cors():
    """Debug endpoint to check CORS configuration"""
    return {
        "cors_origins": settings.cors_origins_list,
        "cors_origins_env": settings.CORS_ORIGINS,
    }


@app.get("/readyz")
async def readyz():
    try:
        async with db.acquire() as conn:
            await conn.fetchval("SELECT 1")
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return {"status": "not_ready", "database": "disconnected"}
