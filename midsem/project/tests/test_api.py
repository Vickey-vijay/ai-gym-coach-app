"""Focused checks for the V1 chat contract and privacy behavior."""

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.config import DEFAULT_MODEL, MODEL_NAME, resolve_model
from app.coach import CoachFailure, build_transcript, generate_reply
from app.schemas import ChatRequest, ConversationTurn


def test_chat_rejects_empty_message() -> None:
    with pytest.raises(ValidationError):
        ChatRequest.model_validate({"message": "   ", "history": []})


def test_transcript_preserves_turn_order_and_roles() -> None:
    history = [
        ConversationTurn(role="user", content="I want to get stronger."),
        ConversationTurn(role="assistant", content="How many days can you train?"),
    ]

    transcript = build_transcript(history, "Three days.")

    assert transcript.index("User: I want to get stronger.") < transcript.index(
        "Coach: How many days can you train?"
    )
    assert transcript.endswith("User: Three days.\n\nCoach:")


def test_gemini_request_disables_provider_storage() -> None:
    calls: dict[str, object] = {}

    class FakeInteractions:
        def create(self, **kwargs: object) -> SimpleNamespace:
            calls.update(kwargs)
            return SimpleNamespace(output_text="Start with two full-body days.")

    class FakeClient:
        def __init__(self, *, api_key: str) -> None:
            assert api_key == "test-key"
            self.interactions = FakeInteractions()

    reply = generate_reply("Suggest a routine.", [], "test-key", FakeClient)

    assert reply == "Start with two full-body days."
    assert calls["store"] is False
    assert calls["model"] == MODEL_NAME


def test_provider_rate_limit_has_plain_user_message() -> None:
    class RateLimitError(Exception):
        code = 429

    class FakeInteractions:
        def create(self, **kwargs: object) -> None:
            raise RateLimitError()

    class FakeClient:
        def __init__(self, *, api_key: str) -> None:
            self.interactions = FakeInteractions()

    with pytest.raises(CoachFailure) as caught:
        generate_reply("Make a plan.", [], "test-key", FakeClient)

    assert caught.value.status_code == 429
    assert "Wait a little" in caught.value.public_message


def test_missing_api_key_has_clear_user_message() -> None:
    with pytest.raises(CoachFailure) as caught:
        generate_reply("Hello", [], "")

    assert caught.value.status_code == 503
    assert ".env file" in caught.value.public_message


def test_empty_provider_reply_is_reported() -> None:
    class FakeInteractions:
        def create(self, **kwargs: object) -> SimpleNamespace:
            return SimpleNamespace(output_text="  ")

    class FakeClient:
        def __init__(self, *, api_key: str) -> None:
            self.interactions = FakeInteractions()

    with pytest.raises(CoachFailure) as caught:
        generate_reply("Hello", [], "test-key", FakeClient)

    assert caught.value.status_code == 502
    assert "empty reply" in caught.value.public_message


def test_default_model_is_flash_lite_and_can_be_overridden() -> None:
    assert DEFAULT_MODEL == "gemini-3.1-flash-lite"
    assert resolve_model(None) == DEFAULT_MODEL
    assert resolve_model("   ") == DEFAULT_MODEL
    assert resolve_model(" gemini-test-model ") == "gemini-test-model"


def test_invalid_api_key_reply_from_gemini_is_reported_as_a_key_problem() -> None:
    class KeyError400(Exception):
        code = 400

    class FakeInteractions:
        def create(self, **kwargs: object) -> None:
            raise KeyError400("API key not valid. Please pass a valid API key.")

    class FakeClient:
        def __init__(self, *, api_key: str) -> None:
            self.interactions = FakeInteractions()

    with pytest.raises(CoachFailure) as caught:
        generate_reply("Hello", [], "wrong-key", FakeClient)

    assert caught.value.status_code == 503
    assert "rejected the API key" in caught.value.public_message
