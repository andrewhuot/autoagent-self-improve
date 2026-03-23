"""AutoAgent Self-Improvement API — FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.agents import router as agents_router
from .api.dashboard import router as dashboard_router
from .api.evals import router as evals_router
from .api.experiments import router as experiments_router
from .api.feedback import router as feedback_router
from .api.improvements import router as improvements_router
from .api.optimization import router as optimization_router
from .api.safety import router as safety_router
from .api.seed import router as seed_router

@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    """Initialize on startup. Using in-memory store — no DB setup needed."""
    yield


app = FastAPI(
    title="AutoAgent Self-Improvement API",
    description="REST API for a recursively self-improving agent optimization system. "
    "Agents get better over time through LLM-as-judge scoring, human preference feedback, "
    "and continuous optimization: observe → analyze → propose → test → deploy.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(agents_router)
app.include_router(feedback_router)
app.include_router(experiments_router)
app.include_router(improvements_router)
app.include_router(dashboard_router)
app.include_router(safety_router)
app.include_router(evals_router)
app.include_router(optimization_router)
app.include_router(seed_router)


@app.get("/api/health")
async def health_check() -> dict:
    return {"status": "healthy", "service": "autoagent-self-improvement"}


