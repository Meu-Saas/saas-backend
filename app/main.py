from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from contextlib import asynccontextmanager
from app.core.database import db
from app.core.config import settings
from app.core.middleware import RequestIdMiddleware, RateLimitMiddleware
from app.api.v1 import router as v1_router
from app.routers import auth, accounts, meetings, opportunities
import logging
import traceback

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


# Custom middleware to catch exceptions and add CORS headers to error responses
class CORSExceptionMiddleware(BaseHTTPMiddleware):
    """Middleware to ensure CORS headers are added to all responses, including errors."""
    
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except Exception as e:
            logger.error(f"Unhandled exception: {e}\n{traceback.format_exc()}")
            
            # Get the origin from the request
            origin = request.headers.get("origin", "")
            
            # Create error response with CORS headers
            response = JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"}
            )
            
            # Add CORS headers if origin is allowed
            if origin in settings.cors_origins_list:
                response.headers["Access-Control-Allow-Origin"] = origin
                response.headers["Access-Control-Allow-Credentials"] = "true"
                response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
                response.headers["Access-Control-Allow-Headers"] = "*"
            
            return response


# Global exception handler to ensure CORS headers on all error responses
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception handler: {exc}\n{traceback.format_exc()}")
    
    origin = request.headers.get("origin", "")
    
    # Always include error message for debugging (can be disabled in production later)
    response = JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc), "type": type(exc).__name__}
    )
    
    # Add CORS headers if origin is allowed
    if origin in settings.cors_origins_list:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Vary"] = "Origin"
    
    return response


# Middleware order is IMPORTANT in FastAPI/Starlette:
# - Middleware added FIRST is executed LAST (innermost)
# - Middleware added LAST is executed FIRST (outermost)
# 
# We want CORS to be executed FIRST (outermost) so it can add headers to ALL responses.
# Therefore, CORS middleware must be added LAST.

logger.info(f"Configuring CORS with origins: {settings.cors_origins_list}")

# Add middleware in order: RequestId -> RateLimit -> CORSException -> CORS
# This means execution order is: CORS -> CORSException -> RateLimit -> RequestId
app.add_middleware(RequestIdMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(CORSExceptionMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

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
