"""Application bootstrap — loads config, registers middleware, maps URLs."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.app.url_mappings import map_urls
from app.middleware.context import AppContextMiddleware
from app.models.error import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    from app.db.connect import engine
    await engine.dispose()


def bootstrap_app() -> FastAPI:
    app = FastAPI(
        title="Starter Backend",
        description="Authentication & API backend",
        version="0.1.0",
        lifespan=lifespan,
    )
    register_middlewares(app)
    register_error_handlers(app)
    map_urls(app)
    return app


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error_type": exc.error_type, "errors": [exc.detail]},
        )


def register_middlewares(app: FastAPI) -> None:
    # The Next.js BFF proxies same-origin in prod; CORS here eases local dev.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(AppContextMiddleware)
