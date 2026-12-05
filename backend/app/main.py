"""App factory ModelBench: lifecycle, CORS lokal, registrasi router."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import get_settings
from app.routes import health, models, runs

logger = logging.getLogger("modelbench")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logging.basicConfig(level=settings.log_level.upper())
    # Guard konfigurasi: tolak base URL remote tanpa flag eksplisit.
    settings.assert_router_allowed()
    settings.data_path.mkdir(parents=True, exist_ok=True)
    logger.info("ModelBench %s start; settings=%s", __version__, settings.redacted())
    # TODO(tahap 5): recovery run yatim -> `interrupted` di sini.
    yield
    # TODO(tahap 5): batalkan task aktif dan flush event bus di sini.
    logger.info("ModelBench stop")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ModelBench",
        version=__version__,
        description="Benchmark model 9router ([OI]-compatible)",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix="/api", tags=["health"])
    app.include_router(models.router, prefix="/api", tags=["models"])
    app.include_router(runs.router, prefix="/api", tags=["runs"])
    return app


app = create_app()
