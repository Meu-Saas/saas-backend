from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.routers import auth, accounts, meetings, opportunities
from app.core.database import db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up KAM CRM API...")
    await db.connect()
    yield
    logger.info("Shutting down KAM CRM API...")
    await db.disconnect()

app = FastAPI(
    title="KAM CRM API",
    description="Key Account Management CRM with AI-powered meeting insights",
    version="1.0.0",
    lifespan=lifespan
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(meetings.router)
app.include_router(opportunities.router)

@app.get("/healthz")
async def healthz():
    """Health check with database connectivity test"""
    try:
        async with db.acquire() as conn:
            await conn.fetchval("SELECT 1")
            table_exists = await conn.fetchval(
                "SELECT to_regclass('public.users') IS NOT NULL"
            )
        return {
            "status": "ok",
            "database": "connected",
            "migrations": "applied" if table_exists else "pending"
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
        "message": "KAM CRM API",
        "version": "1.0.0",
        "docs": "/docs"
    }
