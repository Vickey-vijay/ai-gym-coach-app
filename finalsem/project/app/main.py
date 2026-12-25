"""FastAPI entry point for profile, exercise library, chat, and static UI routes."""

import logging
from contextlib import asynccontextmanager
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.responses import FileResponse, JSONResponse

from app import window_watch
from app.coach import CoachFailure, generate_reply
from app.config import APP_LOG, FRONTEND_DIST, gemini_api_key
from app.exercises import EXERCISES, EXERCISE_BY_ID
from app.profile_store import (
    delete_profile,
    get_profile,
    initialize_database,
    save_profile,
)
from app.response_parser import parse_coach_output
from app.schemas import ChatRequest, ChatResponse, Profile, ProfileSubmission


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


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Prepare local profile storage before serving requests."""
    await run_in_threadpool(initialize_database)
    yield


app = FastAPI(title="AI Gym Coach", version="2.0.0", lifespan=lifespan)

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


@app.get("/profile", response_model=Profile | None)
async def read_profile() -> Profile | None:
    """Return the one profile stored on this computer, or null when unset."""
    try:
        return await run_in_threadpool(get_profile)
    except Exception as error:
        logger.error("Could not load profile; error_type=%s", type(error).__name__)
        raise HTTPException(
            status_code=500,
            detail="The local profile could not be read. Check the project data folder.",
        ) from None


@app.post("/profile", response_model=Profile)
@app.put("/profile", response_model=Profile)
async def write_profile(submission: ProfileSubmission) -> Profile:
    """Save an editable profile after the user accepts Gemini transmission."""
    try:
        return await run_in_threadpool(save_profile, submission.profile)
    except Exception as error:
        logger.error("Could not save profile; error_type=%s", type(error).__name__)
        raise HTTPException(
            status_code=500,
            detail="The profile could not be saved on this computer. Please try again.",
        ) from None


@app.delete("/profile")
async def clear_profile() -> dict[str, str]:
    """Clear the locally stored profile."""
    try:
        await run_in_threadpool(delete_profile)
    except Exception as error:
        logger.error("Could not delete profile; error_type=%s", type(error).__name__)
        raise HTTPException(
            status_code=500,
            detail="The local profile could not be deleted. Please try again.",
        ) from None
    return {"status": "deleted"}


@app.get("/exercises")
def exercise_library() -> list[dict[str, str]]:
    """List exercise references that have a bundled image."""
    return EXERCISES


@app.get("/exercises/{exercise_id}.png")
def exercise_image(exercise_id: str) -> FileResponse:
    """Serve a known bundled image before the metadata route can match its path."""
    if exercise_id not in EXERCISE_BY_ID:
        raise HTTPException(status_code=404, detail="Exercise image not found.")
    image_path = FRONTEND_DIST / "exercises" / f"{exercise_id}.png"
    if not image_path.is_file():
        raise HTTPException(status_code=404, detail="Exercise image not found.")
    return FileResponse(image_path, media_type="image/png")


@app.get("/exercises/{exercise_id}")
def read_exercise(exercise_id: str) -> dict[str, str]:
    """Return metadata and the bundled image path for one known exercise."""
    exercise = EXERCISE_BY_ID.get(exercise_id)
    if exercise is None:
        raise HTTPException(status_code=404, detail="Exercise reference not found.")
    return {**exercise, "image_url": f"/exercises/{exercise_id}.png"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Generate a reply with the saved local profile and session history."""
    profile = await run_in_threadpool(get_profile)
    try:
        raw_reply = await run_in_threadpool(
            generate_reply,
            request.message,
            request.history,
            gemini_api_key(),
            None,
            profile,
        )
    except CoachFailure as error:
        if error.status_code >= 500:
            logger.info("Chat request could not be completed; status=%s", error.status_code)
        raise HTTPException(
            status_code=error.status_code, detail=error.public_message
        ) from None
    reply, routine, exercise_ids = parse_coach_output(raw_reply)
    return ChatResponse(reply=reply, routine=routine, exercise_ids=exercise_ids)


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
                "detail": "The web page has not been built yet. Run setup.bat from finalsem\\project first."
            },
        )
