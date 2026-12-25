"""Checks for the routine table parser, the exercise-image markers and the exercise library."""

import json
from pathlib import Path

from app.exercises import EXERCISE_BY_ID, EXERCISES
from app.response_parser import parse_coach_output

IMAGE_DIR = Path(__file__).resolve().parents[1] / "frontend" / "public" / "exercises"


def routine_block(exercise_id: str = "push-up", extra: dict | None = None) -> str:
    exercise = {"exercise_id": exercise_id, "name": "Push-up", "sets": 3, "reps": "8-12", "rest_seconds": 90}
    exercise.update(extra or {})
    payload = {"days": [{"day": "Day 1 - Upper body", "exercises": [exercise]}]}
    return f"<routine_json>{json.dumps(payload)}</routine_json>"


def test_valid_routine_is_extracted_and_removed_from_the_text() -> None:
    text, routine, ids = parse_coach_output("Here is your plan.\n" + routine_block())

    assert text == "Here is your plan."
    assert routine is not None
    assert routine.days[0].exercises[0].exercise_id == "push-up"
    assert ids == []


def test_routine_with_unknown_exercise_id_is_dropped() -> None:
    text, routine, _ = parse_coach_output("Plan below.\n" + routine_block("moonwalk"))

    assert routine is None
    assert "routine_json" not in text


def test_broken_json_does_not_raise_and_is_hidden() -> None:
    text, routine, _ = parse_coach_output("Plan.\n<routine_json>{not json</routine_json>")

    assert routine is None
    assert text == "Plan."


def test_routine_with_too_many_sets_is_rejected() -> None:
    _, routine, _ = parse_coach_output(routine_block(extra={"sets": 11}))

    assert routine is None


def test_exercise_markers_are_collected_once_and_stripped() -> None:
    text, routine, ids = parse_coach_output(
        "Keep your chest up.\n[show: squat]\nKnees out.\n[show: Squat]\n[show: plank]"
    )

    assert routine is None
    assert ids == ["squat", "plank"]
    assert "[show" not in text
    assert "Keep your chest up." in text


def test_unknown_marker_is_removed_without_an_image() -> None:
    text, _, ids = parse_coach_output("Try this.\n[show: unicorn-pose]")

    assert ids == []
    assert "[show" not in text


def test_plain_reply_passes_through_unchanged() -> None:
    assert parse_coach_output("Drink water and rest well.") == ("Drink water and rest well.", None, [])


def test_library_has_24_unique_exercises() -> None:
    assert len(EXERCISES) == 24
    assert len(EXERCISE_BY_ID) == 24


def test_every_exercise_has_a_bundled_png_image() -> None:
    missing = [e["id"] for e in EXERCISES if not (IMAGE_DIR / f"{e['id']}.png").is_file()]
    assert missing == []


def test_rest_days_with_no_exercises_are_dropped_from_the_table() -> None:
    payload = {
        "days": [
            {"day": "Day 1 - Full body", "exercises": [{"exercise_id": "squat", "name": "Squat", "sets": 3, "reps": "10", "rest_seconds": 60}]},
            {"day": "Day 2 - Rest", "exercises": []},
            {"day": "Day 3 - Full body", "exercises": [{"exercise_id": "plank", "name": "Plank", "sets": 3, "reps": "30 s", "rest_seconds": 45}]},
        ]
    }
    text, routine, _ = parse_coach_output("Plan.\n<routine_json>" + json.dumps(payload) + "</routine_json>")

    assert routine is not None
    assert [day.day for day in routine.days] == ["Day 1 - Full body", "Day 3 - Full body"]
    assert text == "Plan."


def test_a_routine_made_only_of_rest_days_is_not_shown() -> None:
    payload = {"days": [{"day": "Day 1 - Rest", "exercises": []}]}
    _, routine, _ = parse_coach_output("<routine_json>" + json.dumps(payload) + "</routine_json>")

    assert routine is None
