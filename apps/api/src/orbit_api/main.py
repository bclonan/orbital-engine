from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from orbit_api.application.runtime import build_runtime
from orbit_api.config import get_config

CONFIG = get_config()
BASE_PATH = Path(CONFIG.base_path)
runtime = build_runtime(BASE_PATH)

app = FastAPI(
    title=CONFIG.api_title,
    version=CONFIG.api_version,
    description=CONFIG.api_description,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CONFIG.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from orbit_api.api.routes import router  # noqa: E402

app.include_router(router)
