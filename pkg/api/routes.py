"""FastAPI routes for agent-vcr."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from pkg.models.cassette import Cassette, CassetteSummary, DiffResult
from pkg.recorder.tape import TapeRecorder
from pkg.player.replay import ReplayPlayer
from pkg.diff.comparator import CassetteComparator

router = APIRouter()
recorder = TapeRecorder()
comparator = CassetteComparator()


@router.get("/v1/health")
async def health():
    return {"status": "ok", "service": "agent-vcr"}


@router.post("/v1/cassettes/start")
async def start_recording(body: dict):
    cassette_id = recorder.start_recording(
        agent_id=body.get("agent_id", "unknown"),
        task=body.get("task", ""),
        model=body.get("model"),
        tags=body.get("tags", []),
    )
    return {"cassette_id": cassette_id}


@router.post("/v1/cassettes/{cassette_id}/record")
async def record_interaction(cassette_id: str, body: dict):
    itype = body.get("interaction_type", "")
    try:
        if itype == "tool_call":
            recorder.record_tool_call(
                cassette_id,
                tool_name=body["tool_name"],
                tool_input=body.get("tool_input", {}),
                tool_output=body.get("tool_output"),
                duration_ms=body.get("duration_ms"),
            )
        elif itype == "tool_result":
            recorder.record_tool_result(
                cassette_id,
                tool_name=body.get("tool_name", ""),
                tool_output=body.get("tool_output"),
                duration_ms=body.get("duration_ms"),
            )
        elif itype == "llm_request":
            recorder.record_llm_request(
                cassette_id,
                model=body.get("model", ""),
                messages=body.get("messages", []),
            )
        elif itype == "llm_response":
            recorder.record_llm_response(
                cassette_id,
                model=body.get("model", ""),
                response=body.get("response", {}),
                tokens_used=body.get("tokens_used"),
                cost_usd=body.get("cost_usd"),
                duration_ms=body.get("duration_ms"),
            )
        elif itype == "error":
            recorder.record_error(
                cassette_id,
                error_type=body.get("error_type", "unknown"),
                error_message=body.get("error_message", ""),
            )
        else:
            raise HTTPException(400, f"Unknown interaction_type: {itype}")
    except ValueError as e:
        raise HTTPException(404, str(e))
    return {"status": "recorded", "cassette_id": cassette_id}

@router.post("/v1/cassettes/{cassette_id}/stop")
async def stop_recording(cassette_id: str, body: dict | None = None):
    body = body or {}
    try:
        cassette = recorder.stop_recording(cassette_id, failed=body.get("failed", False))
    except ValueError as e:
        raise HTTPException(404, str(e))
    return cassette.model_dump(mode="json")


@router.get("/v1/cassettes")
async def list_cassettes():
    return recorder.list_cassettes()


@router.get("/v1/cassettes/{cassette_id}")
async def get_cassette(cassette_id: str):
    cassette = recorder.load_cassette(cassette_id)
    if not cassette:
        raise HTTPException(404, f"Cassette not found: {cassette_id}")
    return cassette.model_dump(mode="json")


@router.get("/v1/cassettes/{cassette_id}/replay")
async def get_replay_view(cassette_id: str):
    cassette = recorder.load_cassette(cassette_id)
    if not cassette:
        raise HTTPException(404, f"Cassette not found: {cassette_id}")
    player = ReplayPlayer(cassette)
    return {
        "cassette_id": cassette_id,
        "total_interactions": len(cassette.interactions),
        "tool_calls": [i.model_dump(mode="json") for i in cassette.tool_calls],
        "llm_calls": [i.model_dump(mode="json") for i in cassette.llm_calls],
    }


@router.post("/v1/cassettes/diff")
async def diff_cassettes(body: dict):
    a = recorder.load_cassette(body.get("cassette_a", ""))
    b = recorder.load_cassette(body.get("cassette_b", ""))
    if not a:
        raise HTTPException(404, f"Cassette not found: {body.get('cassette_a')}")
    if not b:
        raise HTTPException(404, f"Cassette not found: {body.get('cassette_b')}")
    result = comparator.compare(a, b)
    return result.model_dump(mode="json")
