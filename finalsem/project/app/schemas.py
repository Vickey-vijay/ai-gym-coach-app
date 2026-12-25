"""Validated API and coach-response shapes for the final-semester app."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class ConversationTurn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    age: int = Field(ge=13, le=110)
    height_cm: float = Field(ge=90, le=230)
    weight_kg: float = Field(ge=25, le=350)
    goal: Literal["muscle_gain", "fat_loss", "general_fitness", "strength"]
    experience: Literal["beginner", "intermediate", "advanced"]
    equipment: list[Annotated[str, Field(min_length=1, max_length=40)]] = Field(
        min_length=1, max_length=12
    )
    limitations: str = Field(default="", max_length=500)
    updated_at: str | None = None


class ProfileSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profile: Profile
    consent_to_gemini: Literal[True]


class ExercisePlan(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    exercise_id: str = Field(pattern=r"^[a-z0-9-]{2,48}$")
    name: str = Field(min_length=2, max_length=80)
    sets: int = Field(ge=1, le=10)
    reps: str = Field(min_length=1, max_length=40)
    rest_seconds: int = Field(ge=0, le=600)


class RoutineDay(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    day: str = Field(min_length=2, max_length=32)
    exercises: list[ExercisePlan] = Field(min_length=1, max_length=12)


class RoutinePlan(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    days: list[RoutineDay] = Field(min_length=1, max_length=7)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=2000)
    history: list[ConversationTurn] = Field(default_factory=list, max_length=40)


class ChatResponse(BaseModel):
    reply: str
    routine: RoutinePlan | None = None
    exercise_ids: list[str] = Field(default_factory=list)
