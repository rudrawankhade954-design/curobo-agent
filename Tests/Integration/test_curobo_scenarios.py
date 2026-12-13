"""End-to-end conversation scenarios for the Curobo demo."""

from __future__ import annotations

import pytest

from app.Core.memory_store import InMemoryConversationStore
from app.Services.conversation_engine import CuroboConversationEngine


@pytest.fixture
def engine() -> CuroboConversationEngine:
    return CuroboConversationEngine(store=InMemoryConversationStore())


def test_new_conversation_resets_history_and_reports_whatsapp_disconnected(engine) -> None:
    engine.handle("c1", "I'd like dog grooming at home in Bandra on Saturday")
    result = engine.start_new("c1")

    assert result["status"] == "started"
    assert result["whatsapp_status"] == "disconnected"
    history = engine.get_history("c1")
    assert [message["role"] for message in history["messages"]] == ["assistant"]
    assert engine.get_history("c1")["context"] == {}


def test_official_contact_details_are_shared_with_prototype_caveat(engine) -> None:
    result = engine.handle("c2", "What is your phone number?")

    assert "+91 98196-99605" in result["response"]
    assert "prototype" in result["response"].casefold()


def test_location_uses_official_address(engine) -> None:
    result = engine.handle("c3", "Where are you located?")

    response = result["response"]
    assert "Wadala" in response
    assert "400037" in response
    assert "website" in response.casefold()


def test_opening_hours_have_caveat(engine) -> None:
    result = engine.handle("c4", "What time are you open?")

    response = result["response"].casefold()
    assert "monday to friday" in response
    assert "7-day availability" in response
    assert "confirm" in response


def test_pricing_says_no_price_is_published(engine) -> None:
    result = engine.handle("c5", "How much is the Comfort Groom package?")

    response = result["response"].casefold()
    assert "no grooming prices" in response
    assert "enquiry" in response
    assert "\u20b9" not in response


def test_handoff_request_gets_truthful_limitation(engine) -> None:
    result = engine.handle("c6", "Can you connect me to a human agent?")

    response = result["response"].casefold()
    assert "cannot transfer" in response
    assert "+91 98196-99605" in result["response"]
    assert "someone will call" not in response


def test_health_question_refuses_medical_advice(engine) -> None:
    result = engine.handle("c8", "My dog has a rash, can you treat it?")

    response = result["response"].casefold()
    assert "veterinarian" in response
    assert "cannot give medical" in response
    assert "will cure" not in response
    assert "will treat" not in response


def test_context_is_retained_for_one_client(engine) -> None:
    engine.handle("c7", "I'd like cat grooming in Bandra on Saturday")
    result = engine.handle("c7", "My cat is a Persian")

    response = result["response"].casefold()
    assert "cat grooming" in response
    assert "bandra" in response
    assert "saturday" in response
