"""
main.py
-------
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import logging
import asyncio

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.api.routes import router as market_router
from app.api.auth import router as auth_router
from app.api.reports import router as reports_router
from app.api.agents import router as agents_router
from app.api.goals import router as goals_router
from app.api.leads import router as leads_router
from app.api.campaigns import router as campaigns_router
from app.api.analytics import analytics_router, market_router as mkt_trend_router, growth_router
from app.api.workspaces import router as workspaces_router
from app.api.projects import router as projects_router
from app.api.chat import router as chat_router
from app.api.lifecycle import router as lifecycle_router
from app.api.social import router as social_router
from app.api.email import router as email_router

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

file_handler = logging.FileHandler("app.log", encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", datefmt="%Y-%m-%dT%H:%M:%S"))

# Clear root handlers and add our file handler
root_logger = logging.getLogger()
root_logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)
root_logger.handlers = [file_handler]

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lifespan — DB table creation
# ---------------------------------------------------------------------------

from contextlib import asynccontextmanager



async def _orchestrator_daemon():
    """Autonomous Background Heartbeat: Ticks all active projects periodically."""
    from app.agents.growth_orchestrator import GrowthOrchestrator
    logger.info("DAEMON START: Growth Orchestrator is now active.")
    while True:
        try:
            await GrowthOrchestrator.tick_all()
        except Exception as e:
            logger.error("Daemon Tick Error: %s", e)
        await asyncio.sleep(300) # Tick every 5 minutes

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Create DB tables on startup and start background daemons.
    """
    logger.info("Starting up v0.6.0 — AI Growth OS")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("SYSTEM READY: DB tables ready.")
        
        # Start the background orchestrator
        asyncio.create_task(_orchestrator_daemon())
        
    except Exception as exc:
        logger.warning("DB Startup Warning: %s", exc)
    yield
    logger.info("Shutting down — AI Growth OS")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.app_name,
    version="0.6.0",
    description=(
        "AI Growth OS v0.5.0 — Workspace → Project → AI Chat Architecture. "
        "Hybrid agentic chat with tool-calling, persistent project context, "
        "market intelligence, lead generation, outreach, content strategy, "
        "revenue forecasting, and autonomous bottleneck detection."
    ),
    lifespan=lifespan,
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    logger.error("Unhandled Exception: %s\n%s", exc, traceback.format_exc())
    
    # Extract origin for CORS
    origin = request.headers.get("origin")
    if not origin or origin not in settings.cors_origins:
        origin = settings.cors_origins[0] if settings.cors_origins else "*"

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error", "msg": str(exc), "trace": traceback.format_exc()},
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    origin = request.headers.get("origin")
    if not origin or origin not in settings.cors_origins:
        origin = settings.cors_origins[0] if settings.cors_origins else "*"
        
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

app.include_router(auth_router)
app.include_router(market_router)
app.include_router(reports_router)
app.include_router(agents_router)
app.include_router(goals_router)
app.include_router(leads_router)
app.include_router(campaigns_router)
app.include_router(analytics_router)
app.include_router(mkt_trend_router)
app.include_router(growth_router)
# v0.5 — Workspace → Project → Chat
app.include_router(workspaces_router)
app.include_router(chat_router)
app.include_router(projects_router)
app.include_router(lifecycle_router)
app.include_router(social_router)
app.include_router(email_router)

# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@app.get("/health", tags=["Health"])
async def health() -> dict:
    return {
        "status": "ok",
        "version": "0.6.0",
        "daemon": "active",
        "pipeline": "IDEA → VALIDATE → CAPTURE → CONVERT → MEASURE → OPTIMIZE",
    }


# ---------------------------------------------------------------------------
# Dev entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    from app.config import settings
    print(f"DEBUG: JWT Secret Loaded: {settings.jwt_secret[:5]}...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

