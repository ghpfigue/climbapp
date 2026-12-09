from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from .config import Settings
from .request_logging import RequestLoggingMiddleware


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


def create_app() -> FastAPI:
    app = FastAPI(title=Settings().name)
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse()

    return app


app = create_app()
