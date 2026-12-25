"""Extract the optional routine table and exercise-image markers from Gemini text."""

import json
import re

from pydantic import ValidationError

from app.exercises import EXERCISE_BY_ID
from app.schemas import RoutinePlan

ROUTINE_BLOCK = re.compile(r"<routine_json>\s*(.*?)\s*</routine_json>", re.DOTALL | re.I)
EXERCISE_TAG = re.compile(r"\[show:\s*([a-z0-9-]+)\s*\]", re.I)


def parse_coach_output(reply: str) -> tuple[str, RoutinePlan | None, list[str]]:
    """Return readable coach text, a validated routine, and known image IDs."""
    routine: RoutinePlan | None = None
    match = ROUTINE_BLOCK.search(reply)
    if match:
        try:
            routine_data = json.loads(match.group(1))
            if isinstance(routine_data, dict) and isinstance(routine_data.get("days"), list):
                # The model often lists rest days with no exercises; the table shows training days only.
                routine_data["days"] = [
                    day
                    for day in routine_data["days"]
                    if not (isinstance(day, dict) and day.get("exercises") == [])
                ]
            parsed = RoutinePlan.model_validate(routine_data)
            if all(
                exercise.exercise_id in EXERCISE_BY_ID
                for day in parsed.days
                for exercise in day.exercises
            ):
                routine = parsed
        except (json.JSONDecodeError, ValidationError, TypeError):
            routine = None
        reply = ROUTINE_BLOCK.sub("", reply).strip()

    ids: list[str] = []

    def collect(match: re.Match[str]) -> str:
        exercise_id = match.group(1).lower()
        if exercise_id in EXERCISE_BY_ID and exercise_id not in ids:
            ids.append(exercise_id)
        return ""

    readable = EXERCISE_TAG.sub(collect, reply).strip()
    return readable, routine, ids
