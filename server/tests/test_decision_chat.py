import asyncio
import json

from httpx import ASGITransport, AsyncClient
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.ui.vercel_ai import VercelAIAdapter

from app.agent import agent
from app.decision import CANNED_REPLY
from app.main import app
from tests.conftest import ORIGIN, chat_body
from tests.test_decision import FakeJev


def _events(body: str) -> list[dict]:
    events = []
    for line in body.splitlines():
        if not line.startswith("data: ") or line == "data: [DONE]":
            continue
        events.append(json.loads(line.removeprefix("data: ")))
    return events


def _post(body: dict, *, model, fake: FakeJev | None, show: bool = False):
    async def go():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as http:
            app.state.jev = fake
            with agent.override(model=model):
                return await http.post(
                    "/api/chat",
                    json=body,
                    headers={"origin": ORIGIN, "content-type": "application/json"},
                )

    return asyncio.run(go())


def _text_model(sink: dict):
    async def stream(messages, info):
        sink["calls"] = sink.get("calls", 0) + 1
        sink["output_tools"] = [tool.name for tool in info.output_tools]
        sink["function_tools"] = [tool.name for tool in info.function_tools]
        yield "plain reply"

    return FunctionModel(stream_function=stream)


def test_block_streams_canned_reply_and_skips_the_model(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("SHOW_DECISION", "true")
    fake = FakeJev({"extract_instructions": 0.04, "unrelated": 0.96, "present_app_plan": 0.8})
    sink: dict = {}

    async def fail_dispatch(*args, **kwargs):
        raise AssertionError("agent should not run")

    monkeypatch.setattr(VercelAIAdapter, "dispatch_request", fail_dispatch)
    response = _post(chat_body("What's the weather?"), model=_text_model(sink), fake=fake, show=True)
    assert response.status_code == 200
    assert response.headers["x-vercel-ai-ui-message-stream"] == "v1"
    assert "What's the weather?" not in response.text
    events = _events(response.text)
    text = "".join(event.get("delta", "") for event in events if event.get("type") == "text-delta")
    assert text == CANNED_REPLY
    decision = next(event for event in events if event.get("type") == "data-decision")
    assert decision["data"]["guard"] == "block"
    assert decision["data"]["tools"] == []
    assert "weather" not in json.dumps(decision["data"])
    assert sink.get("calls", 0) == 0
    assert fake.calls == 1


def test_pass_exposes_or_hides_the_plan_tool(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("SHOW_DECISION", "false")

    exposed = FakeJev({"extract_instructions": 0.02, "unrelated": 0.2, "present_app_plan": 0.55})
    sink: dict = {}
    response = _post(chat_body("A family ritual app for two kids"), model=_text_model(sink), fake=exposed)
    assert response.status_code == 200
    assert sink["output_tools"] == ["present_app_plan"]
    assert sink["function_tools"] == []
    assert "plain reply" in response.text
    assert "data-decision" not in response.text

    hidden = FakeJev({"extract_instructions": 0.02, "unrelated": 0.1, "present_app_plan": 0.3})
    sink.clear()
    response = _post(chat_body("What have you built?"), model=_text_model(sink), fake=hidden)
    assert response.status_code == 200
    assert sink["output_tools"] == []
    assert "plain reply" in response.text


def test_timeout_error_and_disabled_keep_every_tool(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("JEV_TIMEOUT_SECONDS", "0.05")
    sink: dict = {}
    timed = FakeJev(delay=1)
    response = _post(chat_body(), model=_text_model(sink), fake=timed)
    assert response.status_code == 200
    assert sink["output_tools"] == ["present_app_plan"]
    assert timed.calls == 1

    monkeypatch.setenv("JEV_TIMEOUT_SECONDS", "2")
    sink.clear()
    broken = FakeJev(error=RuntimeError("boom"))
    response = _post(chat_body(), model=_text_model(sink), fake=broken)
    assert response.status_code == 200
    assert sink["output_tools"] == ["present_app_plan"]

    monkeypatch.setenv("JEV_ENABLED", "false")
    sink.clear()
    skipped = FakeJev({"extract_instructions": 0.99, "unrelated": 0.99, "present_app_plan": 0.01})
    response = _post(chat_body(), model=_text_model(sink), fake=skipped)
    assert response.status_code == 200
    assert skipped.calls == 0
    assert sink["output_tools"] == ["present_app_plan"]


def test_match_streams_when_the_decision_chip_is_off(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("SHOW_DECISION", "false")
    fake = FakeJev(
        {
            "extract_instructions": 0.02,
            "unrelated": 0.1,
            "present_app_plan": 0.2,
            "family-aha": 0.82,
            "observatory": 0.2,
            "hosting": 0.1,
        }
    )
    sink: dict = {}
    response = _post(chat_body("A family ritual app"), model=_text_model(sink), fake=fake)
    assert response.status_code == 200
    assert fake.calls == 1
    assert sink["output_tools"] == []
    events = _events(response.text)
    assert not any(event.get("type") == "data-decision" for event in events)
    match = next(event for event in events if event.get("type") == "data-project")
    assert match["data"] == {"id": "family-aha", "probability": 0.82}
    assert "ritual" not in json.dumps(match["data"])
    assert "evening" not in json.dumps(match["data"])


def test_threshold_and_block_send_no_project_match(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("SHOW_DECISION", "false")
    at_threshold = FakeJev(
        {
            "extract_instructions": 0.02,
            "unrelated": 0.1,
            "present_app_plan": 0.2,
            "family-aha": 0.6,
            "observatory": 0.2,
            "hosting": 0.1,
        }
    )
    sink: dict = {}
    response = _post(chat_body("Maybe a family app"), model=_text_model(sink), fake=at_threshold)
    assert response.status_code == 200
    assert "data-project" not in response.text
    assert sink["calls"] == 1

    monkeypatch.setenv("SHOW_DECISION", "true")
    blocked = FakeJev(
        {
            "extract_instructions": 0.04,
            "unrelated": 0.96,
            "present_app_plan": 0.8,
            "family-aha": 0.91,
            "observatory": 0.2,
            "hosting": 0.1,
        }
    )
    sink.clear()
    response = _post(chat_body("What's the weather?"), model=_text_model(sink), fake=blocked)
    assert response.status_code == 200
    assert sink.get("calls", 0) == 0
    assert "data-project" not in response.text
    events = _events(response.text)
    decision = next(event for event in events if event.get("type") == "data-decision")
    assert decision["data"]["guard"] == "block"
    assert decision["data"]["projects"][0] == {"id": "family-aha", "probability": 0.91}
    assert "family-aha" not in decision["data"]["nouls"]
    assert "weather" not in json.dumps(decision["data"])


def test_fail_open_streams_no_project_match(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("JEV_TIMEOUT_SECONDS", "0.05")
    sink: dict = {}
    response = _post(chat_body(), model=_text_model(sink), fake=FakeJev(delay=1))
    assert response.status_code == 200
    assert "data-project" not in response.text
    assert sink["output_tools"] == ["present_app_plan"]

    monkeypatch.setenv("JEV_TIMEOUT_SECONDS", "2")
    sink.clear()
    response = _post(chat_body(), model=_text_model(sink), fake=FakeJev(error=RuntimeError("boom")))
    assert response.status_code == 200
    assert "data-project" not in response.text
    assert sink["output_tools"] == ["present_app_plan"]

    monkeypatch.setenv("JEV_ENABLED", "false")
    sink.clear()
    skipped = FakeJev({"family-aha": 0.99})
    response = _post(chat_body(), model=_text_model(sink), fake=skipped)
    assert response.status_code == 200
    assert skipped.calls == 0
    assert "data-project" not in response.text
    assert sink["output_tools"] == ["present_app_plan"]


def test_decision_part_round_trips_without_blocking_the_next_turn(monkeypatch):
    monkeypatch.setenv("JEV_ENABLED", "true")
    monkeypatch.setenv("SHOW_DECISION", "true")
    fake = FakeJev({"extract_instructions": 0.01, "unrelated": 0.08, "present_app_plan": 0.12})
    first = chat_body("What do you build?")
    first["messages"].append(
        {
            "id": "a1",
            "role": "assistant",
            "parts": [
                {"type": "text", "text": "I build AI apps."},
                {
                    "type": "data-decision",
                    "data": {
                        "guard": "pass",
                        "tools": [],
                        "nouls": {"unrelated": 0.08},
                        "latencyMs": 12,
                    },
                },
            ],
        }
    )
    first["messages"].append(
        {"id": "u2", "role": "user", "parts": [{"type": "text", "text": "And how do you ship them?"}]}
    )
    sink: dict = {}
    response = _post(first, model=_text_model(sink), fake=fake, show=True)
    assert response.status_code == 200
    assert sink["calls"] == 1
    events = _events(response.text)
    decision = next(event for event in events if event.get("type") == "data-decision")
    assert decision["data"]["guard"] == "pass"
    assert decision["data"]["tools"] == []
    assert "ship" not in json.dumps(decision["data"])
