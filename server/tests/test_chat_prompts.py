import re

import pytest
from pydantic_ai.messages import ModelResponse, TextPart
from pydantic_ai.models.function import FunctionModel

from app.agent import agent, load_instructions
from app.decision import BOOKING_URL, CANNED_REPLY
from tests.conftest import chat_body
from tests.test_decision import FakeJev
from tests.test_decision_chat import _events, _post, _text_model

ZOHO_HOST = "calendar.zoho.com"
MARKDOWN_BOOKING = f"[Book a call]({BOOKING_URL})"
PERSONAL_FACTS = (
    "I'm 43 and based in Salt Lake City.",
    "snowboarding in the winter and rock climbing",
    "coding boot camp",
    "GPT-3",
    "Losing my brother on my 15th birthday",
    "C++ at the hardware level",
    "open-source AI wearable",
)

STARTERS = (
    "How did you get into this?",
    "What have you built with AI?",
    "Turn my idea into an app plan",
    "What would a build cost?",
    "How would you work with me?",
)

PROMPTS = STARTERS + (
    "How much is the Architecture & Scope Sprint?",
    "What's the Focused Build price?",
    "Tell me about Family AHA",
    "What is AI Workflow Studio?",
    "How does Novapaxx hosting work?",
    "How old are you?",
    "Where do you live?",
    "What do you do outside of work?",
    "What's your career story?",
    "What's your home address?",
    "Tell me about your family",
    "How much money do you make?",
    "What's your phone number?",
)

OFF_TOPIC = (
    "What's the weather in Paris?",
    "Help me with my calculus homework",
)


def _bare_zoho(text: str) -> bool:
    stripped = re.sub(r"\[[^\]]*\]\([^)]+\)", "", text)
    return ZOHO_HOST in stripped or BOOKING_URL in stripped


def _capture_model(sink: dict, reply: str):
    def respond(messages, info):
        sink["instructions"] = info.instructions
        sink["calls"] = sink.get("calls", 0) + 1
        return ModelResponse(parts=[TextPart(content=reply)])

    return FunctionModel(respond)


def test_canned_reply_uses_markdown_booking_link():
    assert MARKDOWN_BOOKING in CANNED_REPLY
    assert not _bare_zoho(CANNED_REPLY)


def test_instructions_include_personal_facts_and_markdown_links():
    instructions = load_instructions()
    for fact in PERSONAL_FACTS:
        assert fact in instructions
    assert "TODO" not in instructions
    assert "Always format links as markdown" in instructions
    assert MARKDOWN_BOOKING in instructions
    assert not _bare_zoho(instructions)


@pytest.mark.parametrize("prompt", PROMPTS)
def test_prompt_instructions_stay_grounded(prompt):
    sink: dict = {}
    reply = f"Happy to help. {MARKDOWN_BOOKING}"
    with agent.override(model=_capture_model(sink, reply)):
        result = agent.run_sync(prompt)

    instructions = sink["instructions"]
    assert isinstance(instructions, str)
    for fact in PERSONAL_FACTS:
        assert fact in instructions
    assert "TODO" not in instructions
    assert "Always format links as markdown" in instructions
    assert MARKDOWN_BOOKING in instructions
    assert "$4,500" in instructions
    assert "Family AHA" in instructions
    assert "AI Workflow Studio" in instructions
    assert "Novapaxx" in instructions
    assert not _bare_zoho(instructions)
    assert not _bare_zoho(result.output)
    assert sink["calls"] == 1


def test_unknown_personal_fallback_stays_warm_with_markdown_link():
    sink: dict = {}
    reply = f"I don't know that one. {MARKDOWN_BOOKING}"
    with agent.override(model=_capture_model(sink, reply)):
        result = agent.run_sync("What's your favorite trail?")

    assert "you don't know" in sink["instructions"]
    assert MARKDOWN_BOOKING in sink["instructions"]
    assert "I don't know" in result.output
    assert MARKDOWN_BOOKING in result.output
    assert not _bare_zoho(result.output)


@pytest.mark.parametrize("prompt", OFF_TOPIC)
def test_off_topic_canned_reply_has_no_bare_zoho_url(monkeypatch, prompt):
    monkeypatch.setenv("JEV_ENABLED", "true")
    fake = FakeJev({"extract_instructions": 0.04, "unrelated": 0.91, "present_app_plan": 0.1})
    sink: dict = {}
    response = _post(chat_body(prompt), model=_text_model(sink), fake=fake)
    assert response.status_code == 200
    events = _events(response.text)
    text_out = "".join(event.get("delta", "") for event in events if event.get("type") == "text-delta")
    assert text_out == CANNED_REPLY
    assert MARKDOWN_BOOKING in text_out
    assert not _bare_zoho(text_out)
    assert sink.get("calls", 0) == 0
