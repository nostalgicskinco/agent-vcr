"""Replay player — plays back cassettes for deterministic replay."""

from __future__ import annotations

from typing import Any

from pkg.models.cassette import Cassette, Interaction, InteractionType


class ReplayPlayer:
    """Plays back recorded cassettes for deterministic replay."""

    def __init__(self, cassette: Cassette) -> None:
        self.cassette = cassette
        self._position = 0
        self._tool_responses: dict[str, list] = {}
        self._llm_responses: list[dict] = []
        self._build_indexes()

    def _build_indexes(self) -> None:
        """Index responses for fast lookup during replay."""
        for interaction in self.cassette.interactions:
            if interaction.interaction_type == InteractionType.TOOL_RESULT:
                key = interaction.tool_name or ""
                if key not in self._tool_responses:
                    self._tool_responses[key] = []
                self._tool_responses[key].append(interaction.tool_output)
            elif interaction.interaction_type == InteractionType.LLM_RESPONSE:
                self._llm_responses.append(interaction.response or {})

    def next_interaction(self) -> Interaction | None:
        if self._position >= len(self.cassette.interactions):
            return None
        interaction = self.cassette.interactions[self._position]
        self._position += 1
        return interaction

    def peek(self) -> Interaction | None:
        if self._position >= len(self.cassette.interactions):
            return None
        return self.cassette.interactions[self._position]

    def get_tool_response(self, tool_name: str) -> Any | None:
        responses = self._tool_responses.get(tool_name, [])
        if responses:
            return responses.pop(0)
        return None

    def get_llm_response(self) -> dict | None:
        if self._llm_responses:
            return self._llm_responses.pop(0)
        return None

    def reset(self) -> None:
        self._position = 0
        self._build_indexes()

    @property
    def is_complete(self) -> bool:
        return self._position >= len(self.cassette.interactions)

    @property
    def progress(self) -> float:
        total = len(self.cassette.interactions)
        if total == 0:
            return 1.0
        return self._position / total

    @property
    def remaining(self) -> int:
        return len(self.cassette.interactions) - self._position
