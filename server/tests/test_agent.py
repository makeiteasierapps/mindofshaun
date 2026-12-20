import pytest
from pydantic import ValidationError
from pydantic_ai.messages import ModelRequest, ModelResponse, TextPart, ToolCallPart, UserPromptPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

from app.agent import (
    HISTORY_MESSAGES,
    PERSONAL_PATH,
    AppPlan,
    agent,
    build_model,
    load_instructions,
    present_app_plan,
    visible_personal,
)


def sample_plan(**overrides) -> dict:
    data = {
        "idea_one_liner": "A short evening ritual for a family.",
        "who_its_for": "A parent with two kids.",
        "core_features": ["Daily card", "Story", "Letter"],
        "ai_uses": [{"use": "Draft the card", "why": "The copy changes daily", "model_type": "writing model"}],
        "human_or_rule_based": "A person approves the first week of prompts.",
        "phases": [{"name": "Scope", "rough_duration_range": "a call", "goal": "Name what is in and out."}],
        "risks": ["Facts a child might remember need sources."],
        "next_step": "Book a call.",
    }
    data.update(overrides)
    return data


def test_build_model_returns_xai_spec_unchanged():
    assert build_model("xai:grok-4.7") == "xai:grok-4.7"


def test_off_topic_redirect_does_not_call_the_plan_tool():
    seen: dict[str, object] = {}
    calls: list[int] = []

    def respond(messages, info):
        calls.append(1)
        seen["instructions"] = info.instructions
        seen["output_tools"] = [tool.name for tool in info.output_tools]
        seen["function_tools"] = [tool.name for tool in info.function_tools]
        return ModelResponse(
            parts=[
                TextPart(
                    content="I can talk about Shaun's work, his process, hiring him, or a plan for an app."
                )
            ]
        )

    with agent.override(model=FunctionModel(respond)):
        result = agent.run_sync("What's the weather in Paris tomorrow?")

    instructions = seen["instructions"]
    assert isinstance(instructions, str)
    assert "Answer questions about Shaun himself" in instructions
    assert "redirect" in instructions.lower()
    assert "Do not answer the off-topic question" in instructions
    assert "Family AHA" in instructions
    assert "AI Workflow Studio" in instructions
    assert "Novapaxx" in instructions
    assert "Architecture & Scope Sprint" in instructions
    assert "Focused Build (Prototype / V1)" in instructions
    assert "Full MVP" in instructions
    assert "Managed Hosting & Support" in instructions
    assert "$4,500" in instructions
    assert "$500/mo" in instructions
    assert "$12,000" in instructions
    assert "Scope and timeline are confirmed in the Architecture & Scope Sprint." in instructions
    assert "present_app_plan" in seen["output_tools"]
    assert "present_app_plan" not in seen["function_tools"]
    assert calls == [1]
    assert "work" in result.output
    tool_names = [
        getattr(part, "tool_name", None)
        for message in result.all_messages()
        for part in getattr(message, "parts", [])
    ]
    assert "present_app_plan" not in tool_names


def test_app_plan_schema_and_tool_result():
    with pytest.raises(ValidationError):
        AppPlan.model_validate(sample_plan(core_features=["one", "two"]))
    with pytest.raises(ValidationError):
        AppPlan.model_validate(sample_plan(core_features=["1", "2", "3", "4", "5", "6", "7"]))

    assert present_app_plan(AppPlan.model_validate(sample_plan())) == "shown"

    features = AppPlan.model_json_schema()["properties"]["core_features"]
    assert features["minItems"] == 3
    assert features["maxItems"] == 6

    model = TestModel(call_tools=[])
    with agent.override(model=model):
        agent.run_sync("Sketch a plan for a family ritual app.")
    parameters = model.last_model_request_parameters
    output_names = [tool.name for tool in parameters.output_tools]
    function_names = [tool.name for tool in parameters.function_tools]
    assert "present_app_plan" in output_names
    assert "present_app_plan" not in function_names


def test_plan_tool_ends_the_run_in_one_request():
    calls: list[int] = []

    def respond(messages, info):
        calls.append(1)
        return ModelResponse(parts=[ToolCallPart("present_app_plan", sample_plan())])

    with agent.override(model=FunctionModel(respond)):
        result = agent.run_sync("Sketch a plan for a family ritual app.")

    assert calls == [1]
    assert result.output == "shown"
    assert result.usage.requests == 1


def test_history_keeps_the_last_twelve_messages():
    seen: dict[str, int] = {}

    def respond(messages, info):
        seen["count"] = len(messages)
        return ModelResponse(parts=[TextPart(content="ok")])

    history = []
    for index in range(20):
        history.append(ModelRequest(parts=[UserPromptPart(content=f"user {index}")]))
        history.append(ModelResponse(parts=[TextPart(content=f"assistant {index}")]))

    with agent.override(model=FunctionModel(respond)):
        agent.run_sync("latest", message_history=history)

    assert seen["count"] == HISTORY_MESSAGES


def test_instructions_include_personal_rules_and_no_template_text():
    seen: dict[str, object] = {}

    def respond(messages, info):
        seen["instructions"] = info.instructions
        return ModelResponse(parts=[TextPart(content="I don't know that. The booking page is the place to ask.")])

    with agent.override(model=FunctionModel(respond)):
        result = agent.run_sync("What's your favorite trail?")

    instructions = load_instructions()
    assert seen["instructions"] == instructions
    assert "I live in Salt Lake City" in instructions
    assert "I'm 43 and based in Salt Lake City." in instructions
    assert "you don't know" in instructions
    assert "that's one for a call with Shaun" in instructions
    assert "Always format links as markdown" in instructions
    assert "[Book a call](" in instructions
    assert "home address" in instructions
    assert "family or relationship details" in instructions
    assert "finances" in instructions
    assert "health" in instructions
    assert "Do not say whether that information exists" in instructions
    assert "TODO" not in instructions
    assert "TEMPLATE:" not in instructions
    assert "I don't know" in result.output


def test_visible_personal_keeps_prose_and_drops_todos_and_empty_headings():
    text = """
<!-- comment -->
# Background

TODO: not a fact

A real line.

# Empty

TODO: also empty
"""
    assert visible_personal(text) == "# Background\n\nA real line."


_PERSONAL_SECTIONS = (
    "Background",
    "Interests",
    "How I work",
    "Career story",
    "What I'm like to work with",
    "Things I don't share here",
)


def test_personal_file_has_approved_facts_and_no_todos():
    text = PERSONAL_PATH.read_text(encoding="utf-8")
    for title in _PERSONAL_SECTIONS:
        assert f"# {title}\n" in text
    assert "TODO" not in text
    visible = visible_personal(text)
    assert "I'm 43 and based in Salt Lake City." in visible
    assert "snowboarding in the winter and rock climbing" in visible
    assert "coding boot camp" in visible
    assert "GPT-3" in visible
    assert "Losing my brother on my 15th birthday" in visible
    assert "C++ at the hardware level" in visible
    assert "open-source AI wearable" in visible
    instructions = load_instructions()
    assert "I'm 43 and based in Salt Lake City." in instructions
    assert "snowboarding in the winter and rock climbing" in instructions
    assert "TODO" not in instructions
