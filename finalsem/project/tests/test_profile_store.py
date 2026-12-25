"""Checks for the local SQLite profile: save, read back, edit, delete and validation."""

import sqlite3

import pytest
from pydantic import ValidationError

from app.profile_store import delete_profile, get_profile, initialize_database, save_profile
from app.schemas import Profile, ProfileSubmission


def sample_profile(**changes: object) -> Profile:
    values = {
        "age": 28,
        "height_cm": 172.0,
        "weight_kg": 68.5,
        "goal": "muscle_gain",
        "experience": "beginner",
        "equipment": ["dumbbells", "bench"],
        "limitations": "Mild knee discomfort on deep squats",
    }
    values.update(changes)
    return Profile.model_validate(values)


def test_profile_is_none_before_anything_is_saved(tmp_path) -> None:
    assert get_profile(tmp_path / "profile.sqlite3") is None


def test_saved_profile_reads_back_the_same_values(tmp_path) -> None:
    database = tmp_path / "profile.sqlite3"
    saved = save_profile(sample_profile(), database)

    loaded = get_profile(database)

    assert loaded is not None
    assert loaded.model_dump(exclude={"updated_at"}) == sample_profile().model_dump(exclude={"updated_at"})
    assert loaded.updated_at == saved.updated_at
    assert saved.updated_at is not None


def test_editing_replaces_the_single_stored_profile(tmp_path) -> None:
    database = tmp_path / "profile.sqlite3"
    save_profile(sample_profile(), database)
    save_profile(sample_profile(goal="fat_loss", age=30), database)

    with sqlite3.connect(database) as connection:
        count = connection.execute("SELECT COUNT(*) FROM profile").fetchone()[0]
    loaded = get_profile(database)

    assert count == 1
    assert loaded is not None and loaded.goal == "fat_loss" and loaded.age == 30


def test_delete_removes_the_profile_but_keeps_the_database(tmp_path) -> None:
    database = tmp_path / "profile.sqlite3"
    save_profile(sample_profile(), database)

    delete_profile(database)

    assert database.exists()
    assert get_profile(database) is None


def test_delete_without_a_database_does_nothing(tmp_path) -> None:
    delete_profile(tmp_path / "missing.sqlite3")


def test_initialize_database_can_run_twice(tmp_path) -> None:
    database = tmp_path / "nested" / "profile.sqlite3"
    initialize_database(database)
    initialize_database(database)
    assert database.exists()


@pytest.mark.parametrize(
    "changes",
    [
        {"age": 12},
        {"age": 111},
        {"height_cm": 89},
        {"weight_kg": 24},
        {"goal": "get_famous"},
        {"experience": "expert"},
        {"equipment": []},
        {"limitations": "x" * 501},
    ],
)
def test_out_of_range_profile_values_are_rejected(changes: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        sample_profile(**changes)


def test_profile_submission_requires_consent_to_gemini() -> None:
    with pytest.raises(ValidationError):
        ProfileSubmission.model_validate(
            {"profile": sample_profile().model_dump(), "consent_to_gemini": False}
        )
    accepted = ProfileSubmission.model_validate(
        {"profile": sample_profile().model_dump(), "consent_to_gemini": True}
    )
    assert accepted.profile.goal == "muscle_gain"
