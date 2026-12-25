"""Local SQLite persistence for one editable training profile."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from app.config import DATABASE_PATH
from app.schemas import Profile


@contextmanager
def _connection(database_path: Path):
    connection = sqlite3.connect(database_path)
    try:
        connection.execute("PRAGMA secure_delete = ON")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(database_path: Path = DATABASE_PATH) -> None:
    """Create the small local profile table if it does not exist yet."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with _connection(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                age INTEGER NOT NULL,
                height_cm REAL NOT NULL,
                weight_kg REAL NOT NULL,
                goal TEXT NOT NULL,
                experience TEXT NOT NULL,
                equipment_json TEXT NOT NULL,
                limitations TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL
            )
            """
        )


def get_profile(database_path: Path = DATABASE_PATH) -> Profile | None:
    """Load the saved profile, if the user has created one."""
    if not database_path.exists():
        return None
    with _connection(database_path) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    if row is None:
        return None
    values = dict(row)
    values["equipment"] = json.loads(values.pop("equipment_json"))
    values.pop("id")
    return Profile.model_validate(values)


def save_profile(profile: Profile, database_path: Path = DATABASE_PATH) -> Profile:
    """Replace the one local profile and return it with its save time."""
    initialize_database(database_path)
    saved = profile.model_copy(
        update={"updated_at": datetime.now(UTC).isoformat(timespec="seconds")}
    )
    values = saved.model_dump()
    with _connection(database_path) as connection:
        connection.execute(
            """
            INSERT INTO profile (
                id, age, height_cm, weight_kg, goal, experience,
                equipment_json, limitations, updated_at
            ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                age = excluded.age,
                height_cm = excluded.height_cm,
                weight_kg = excluded.weight_kg,
                goal = excluded.goal,
                experience = excluded.experience,
                equipment_json = excluded.equipment_json,
                limitations = excluded.limitations,
                updated_at = excluded.updated_at
            """,
            (
                values["age"],
                values["height_cm"],
                values["weight_kg"],
                values["goal"],
                values["experience"],
                json.dumps(values["equipment"], ensure_ascii=False),
                values["limitations"],
                values["updated_at"],
            ),
        )
    return saved


def delete_profile(database_path: Path = DATABASE_PATH) -> None:
    """Remove the saved profile while keeping the initialized database."""
    if not database_path.exists():
        return
    with _connection(database_path) as connection:
        connection.execute("DELETE FROM profile WHERE id = 1")
    with _connection(database_path) as connection:
        connection.execute("VACUUM")
