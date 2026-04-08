from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from orbit_api.application.runtime import build_runtime

BASE_PATH = Path(__file__).resolve().parents[4]
runtime = build_runtime(BASE_PATH)

app = FastAPI(
    title="Orbit-AI Engine API",
    version="0.1.0",
    description="Adapter-driven orbit extraction, retrieval, anomaly, and reconstruction runtime.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from orbit_api.api.routes import router  # noqa: E402

app.include_router(router)
