"""FastAPI entry point and local static frontend."""

import logging
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.responses import FileResponse, JSONResponse

from app import window_watch
from app.coach import CoachFailure, generate_reply
from app.config import APP_LOG, FRONTEND_DIST, gemini_api_key
from app.schemas import ChatRequest, ChatResponse


def _configure_logging() -> None:
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    if not any(getattr(handler, "_gym_coach_handler", False) for handler in root_logger.handlers):
        file_handler = RotatingFileHandler(
            APP_LOG, maxBytes=1_000_000, backupCount=2, encoding="utf-8"
        )
        file_handler._gym_coach_handler = True  # type: ignore[attr-defined]
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        root_logger.addHandler(file_handler)


_configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Gym Coach", version="1.0.0")

window_watch.start_if_enabled()


@app.middleware("http")
async def no_store_for_home_page(request, call_next):
    """Never let the browser keep an old copy of the home page after a restart."""
    response = await call_next(request)
    if request.url.path in ("/", "/index.html"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Return a minimal liveness response."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Generate a reply using only the current browser session's history."""
    try:
        reply = await run_in_threadpool(
            generate_reply,
            request.message,
            request.history,
            gemini_api_key(),
        )
    except CoachFailure as error:
        if error.status_code >= 500:
            logger.info("Chat request could not be completed; status=%s", error.status_code)
        raise HTTPException(
            status_code=error.status_code, detail=error.public_message
        ) from None
    return ChatResponse(reply=reply)


if FRONTEND_DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=str(FRONTEND_DIST), html=True),
        name="frontend",
    )
else:

    @app.get("/", include_in_schema=False)
    async def frontend_not_built() -> JSONResponse | FileResponse:
        index_file = FRONTEND_DIST / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)
        return JSONResponse(
            status_code=503,
            content={
                "detail": "The web page has not been built yet. Run setup.bat from midsem\\project first."
            },
        )

