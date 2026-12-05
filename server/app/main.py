"""HTTP API and built frontend files. Unknown paths, including unknown /api paths, are 404."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic_ai.ui.vercel_ai import VercelAIAdapter
from pydantic_ai.ui.vercel_ai.response_types import (
    DataChunk,
    DoneChunk,
    FinishChunk,
    FinishStepChunk,
    StartChunk,
    StartStepChunk,
    TextDeltaChunk,
    TextEndChunk,
    TextStartChunk,
)
from typesafe_sdk import AsyncTypeSafeClient, RetryPolicy

from app.agent import MODEL_SETTINGS, USAGE_LIMITS, agent
from app.config import (
    allowed_origin,
    app_env,
    jev_enabled,
    jev_model,
    jev_timeout_seconds,
    show_decision,
    static_dir,
    typesafe_api_key,
)
from app.decision import CANNED_REPLY, Decision, DecisionDeps, decide
from app.guard import ShapeError, check_messages, client_ip, limiter, origin_allowed

logger = logging.getLogger("app.chat")
logger.setLevel(logging.INFO)
logging.getLogger("uvicorn.access").disabled = True


def _wire_logs() -> None:
    """Send decision and chat lines through uvicorn's handler so they show in the server log."""
    parent = logging.getLogger("uvicorn.error")
    for name in ("app.chat", "app.decision"):
        log = logging.getLogger(name)
        log.setLevel(logging.INFO)
        log.parent = parent
        log.propagate = True


_wire_logs()

MAX_BODY_BYTES = 65_536


def log_complete(result: object) -> None:
    usage = getattr(result, "usage", None)
    response = getattr(result, "response", None)
    model_name = getattr(response, "model_name", None)
    logger.info(
        "chat complete model=%s input_tokens=%s output_tokens=%s cache_read_tokens=%s cache_write_tokens=%s requests=%s",
        model_name,
        getattr(usage, "input_tokens", None),
        getattr(usage, "output_tokens", None),
        getattr(usage, "cache_read_tokens", None),
        getattr(usage, "cache_write_tokens", None),
        getattr(usage, "requests", None),
    )


def _jev_client() -> AsyncTypeSafeClient | None:
    if not jev_enabled():
        return None
    key = typesafe_api_key()
    if not key:
        logger.info("jev skipped reason=no_key")
        return None
    try:
        return AsyncTypeSafeClient(
            api_key=key,
            model=jev_model(),
            timeout=jev_timeout_seconds(),
            retry=RetryPolicy(max_retries=0),
        )
    except Exception as exc:
        logger.info("jev skipped type=%s", type(exc).__name__)
        return None


def decision_chunk(decision: Decision) -> DataChunk | None:
    if not show_decision() or not decision.answered:
        return None
    return DataChunk(type="data-decision", data=decision.public())


def match_chunk(decision: Decision) -> DataChunk | None:
    if decision.match is None:
        return None
    return DataChunk(
        type="data-project",
        data={"id": decision.match.id, "probability": decision.match.probability},
    )


def _finish(decision: Decision):
    async def on_complete(result: object) -> AsyncIterator[DataChunk]:
        log_complete(result)
        chunk = decision_chunk(decision)
        if chunk is not None:
            yield chunk
        matched = match_chunk(decision)
        if matched is not None:
            yield matched

    return on_complete


async def _canned_response(request: Request, decision: Decision) -> Response:
    adapter = await VercelAIAdapter.from_request(
        request,
        agent=agent,
        sdk_version=6,
        manage_message_history="client",
    )
    text_id = "reply"

    async def chunks() -> AsyncIterator[object]:
        yield StartChunk()
        yield StartStepChunk()
        yield TextStartChunk(id=text_id)
        yield TextDeltaChunk(id=text_id, delta=CANNED_REPLY)
        yield TextEndChunk(id=text_id)
        chunk = decision_chunk(decision)
        if chunk is not None:
            yield chunk
        matched = match_chunk(decision)
        if matched is not None:
            yield matched
        yield FinishStepChunk()
        yield FinishChunk()
        yield DoneChunk()

    return adapter.streaming_response(chunks())


def _reject(reason: str, status: int) -> JSONResponse:
    limiter.note_rejected()
    logger.info(
        "chat rejected reason=%s rejected=%s accepted=%s",
        reason,
        limiter.rejected,
        limiter.accepted,
    )
    return JSONResponse({"error": reason}, status_code=status)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logging.getLogger("typesafe_sdk").setLevel(logging.WARNING)
    client = _jev_client()
    _app.state.jev = client
    try:
        if client is None:
            async with agent:
                yield
        else:
            async with client, agent:
                yield
    finally:
        _app.state.jev = None


app = FastAPI(
    title="mindofshaun",
    max_body_size=MAX_BODY_BYTES,
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

_cors: dict[str, object] = {
    "allow_origins": [allowed_origin()],
    "allow_methods": ["GET", "POST", "OPTIONS"],
    "allow_headers": ["content-type", "accept"],
    "allow_credentials": False,
}
if app_env() != "production":
    _cors["allow_origin_regex"] = r"http://(localhost|127\.0\.0\.1)(:\d+)?$"
app.add_middleware(CORSMiddleware, **_cors)


@app.exception_handler(HTTPException)
async def http_error(_request: Request, exc: HTTPException) -> JSONResponse:
    status = 404 if exc.status_code == 405 else exc.status_code
    detail = "Not Found" if status == 404 else exc.detail
    return JSONResponse({"detail": detail}, status_code=status)


@app.get("/api/health")
async def health() -> dict[str, bool]:
    return {"ok": True}


@app.post("/api/chat")
async def chat(request: Request) -> Response:
    if not origin_allowed(request.headers.get("origin")):
        return _reject("forbidden", 403)
    try:
        payload = await request.json()
    except Exception:
        logger.error("chat error type=BadJson")
        return _reject("bad request", 400)
    if not isinstance(payload, dict):
        return _reject("bad request", 400)
    try:
        check_messages(payload.get("messages"))
    except ShapeError as exc:
        return _reject(exc.error, 400)
    if not limiter.allow(client_ip(request)):
        return _reject("resting", 429)
    logger.info("chat accepted accepted=%s rejected=%s", limiter.accepted, limiter.rejected)
    try:
        decision = await decide(getattr(request.app.state, "jev", None), payload.get("messages"))
        if decision.blocked:
            return await _canned_response(request, decision)
        deps = DecisionDeps(frozenset(decision.tools)) if decision.answered else None
        return await VercelAIAdapter.dispatch_request(
            request,
            agent=agent,
            sdk_version=6,
            usage_limits=USAGE_LIMITS,
            model_settings=MODEL_SETTINGS,
            on_complete=_finish(decision),
            deps=deps,
            manage_message_history="client",
        )
    except Exception as exc:
        logger.error("chat error type=%s", type(exc).__name__)
        raise


def _static_file(path: str) -> Path | None:
    root = static_dir().resolve()
    if not path or path.endswith("/"):
        return None
    candidate = (root / path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    if candidate.is_file():
        return candidate
    return None


@app.get("/")
async def index() -> FileResponse:
    page = static_dir().resolve() / "index.html"
    if page.is_file():
        return FileResponse(page)
    raise HTTPException(status_code=404)


@app.api_route(
    "/api/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"],
)
async def unknown_api(path: str) -> None:
    raise HTTPException(status_code=404)


@app.get("/{path:path}")
async def static_file(path: str) -> FileResponse:
    if path == "api" or path.startswith("api/"):
        raise HTTPException(status_code=404)
    found = _static_file(path)
    if found is None:
        raise HTTPException(status_code=404)
    return FileResponse(found)
