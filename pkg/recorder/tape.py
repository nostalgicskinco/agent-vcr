"""Tape recorder — captures agent interactions into cassettes."""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path

from pkg.models.cassette import (
    Cassette,
    CassetteStatus,
    Interaction,
    InteractionType,
)


class TapeRecorder:
    """Records agent interactions into cassette files."""

    def __init__(self, cassette_dir: str = "./cassettes") -> None:
        self.cassette_dir = Path(cassette_dir)
        self.cassette_dir.mkdir(parents=True, exist_ok=True)
        self._active: dict[str, Cassette] = {}

    def start_recording(
        self,
        agent_id: str,
        task: str,
        model: str | None = None,
        tags: list[str] | None = None,
        metadata: dict | None = None,
    ) -> str:
        """Start recording a new cassette. Returns cassette ID."""
        cassette_id = f"vcr-{uuid.uuid4().hex[:12]}"
        cassette = Cassette(
            id=cassette_id,
            agent_id=agent_id,
            task=task,
            model=model,
            tags=tags or [],
            metadata=metadata or {},
        )
        self._active[cassette_id] = cassette
        return cassette_id

    def record_tool_call(
        self,
        cassette_id: str,
        tool_name: str,
        tool_input: dict,
        tool_output=None,
        duration_ms: float | None = None,
    ) -> None:
        cassette = self._get_active(cassette_id)
        cassette.add_interaction(Interaction(
            interaction_type=InteractionType.TOOL_CALL,
            tool_name=tool_name,
            tool_input=tool_input,
            tool_output=tool_output,
            duration_ms=duration_ms,
        ))

    def record_tool_result(
        self,
        cassette_id: str,
        tool_name: str,
        tool_output,
        duration_ms: float | None = None,
    ) -> None:
        cassette = self._get_active(cassette_id)
        cassette.add_interaction(Interaction(
            interaction_type=InteractionType.TOOL_RESULT,
            tool_name=tool_name,
            tool_output=tool_output,
            duration_ms=duration_ms,
        ))

    def record_llm_request(
        self,
        cassette_id: str,
        model: str,
        messages: list[dict],
        metadata: dict | None = None,
    ) -> None:
        cassette = self._get_active(cassette_id)
        cassette.add_interaction(Interaction(
            interaction_type=InteractionType.LLM_REQUEST,
            model=model,
            messages=messages,
            metadata=metadata or {},
        ))

    def record_llm_response(
        self,
        cassette_id: str,
        model: str,
        response: dict,
        tokens_used: int | None = None,
        cost_usd: float | None = None,
        duration_ms: float | None = None,
    ) -> None:
        cassette = self._get_active(cassette_id)
        cassette.add_interaction(Interaction(
            interaction_type=InteractionType.LLM_RESPONSE,
            model=model,
            response=response,
            tokens_used=tokens_used,
            cost_usd=cost_usd,
            duration_ms=duration_ms,
        ))

    def record_error(
        self,
        cassette_id: str,
        error_type: str,
        error_message: str,
        metadata: dict | None = None,
    ) -> None:
        cassette = self._get_active(cassette_id)
        cassette.add_interaction(Interaction(
            interaction_type=InteractionType.ERROR,
            metadata={"error_type": error_type, "error_message": error_message, **(metadata or {})},
        ))

    def stop_recording(self, cassette_id: str, failed: bool = False) -> Cassette:
        cassette = self._get_active(cassette_id)
        if failed:
            cassette.fail()
        else:
            cassette.complete()
        self._save(cassette)
        del self._active[cassette_id]
        return cassette

    def get_active(self, cassette_id: str) -> Cassette | None:
        return self._active.get(cassette_id)

    def list_cassettes(self) -> list[str]:
        return [f.stem for f in self.cassette_dir.glob("*.jsonl")]

    def load_cassette(self, cassette_id: str) -> Cassette | None:
        path = self.cassette_dir / f"{cassette_id}.jsonl"
        if not path.exists():
            return None
        lines = path.read_text().strip().split("\n")
        if not lines:
            return None
        # First line is cassette metadata
        header = json.loads(lines[0])
        cassette = Cassette(**header)
        # Remaining lines are interactions
        for line in lines[1:]:
            interaction = Interaction(**json.loads(line))
            cassette.interactions.append(interaction)
        return cassette

    def _save(self, cassette: Cassette) -> None:
        path = self.cassette_dir / f"{cassette.id}.jsonl"
        with open(path, "w") as f:
            header = cassette.model_dump(exclude={"interactions"})
            header["created_at"] = header["created_at"].isoformat() if header.get("created_at") else None
            header["completed_at"] = header["completed_at"].isoformat() if header.get("completed_at") else None
            f.write(json.dumps(header, default=str) + "\n")
            for interaction in cassette.interactions:
                f.write(json.dumps(interaction.model_dump(), default=str) + "\n")

    def _get_active(self, cassette_id: str) -> Cassette:
        cassette = self._active.get(cassette_id)
        if not cassette:
            raise ValueError(f"No active recording: {cassette_id}")
        return cassette
