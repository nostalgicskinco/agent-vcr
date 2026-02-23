"""Cassette models — the recording format for agent runs."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class InteractionType(str, Enum):
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    LLM_REQUEST = "llm_request"
    LLM_RESPONSE = "llm_response"
    OBSERVATION = "observation"
    ERROR = "error"


class CassetteStatus(str, Enum):
    RECORDING = "recording"
    COMPLETE = "complete"
    FAILED = "failed"


class Interaction(BaseModel):
    """A single recorded event in an agent run."""
    sequence: int = 0
    interaction_type: InteractionType
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Tool call fields
    tool_name: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output: Any | None = None
    
    # LLM fields
    model: str | None = None
    messages: list[dict[str, Any]] | None = None
    response: dict[str, Any] | None = None
    tokens_used: int | None = None
    cost_usd: float | None = None
    
    # Timing
    duration_ms: float | None = None
    
    # Metadata
    metadata: dict[str, Any] = Field(default_factory=dict)


class Cassette(BaseModel):
    """A complete recording of an agent run."""
    id: str = ""
    agent_id: str = ""
    task: str = ""
    status: CassetteStatus = CassetteStatus.RECORDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    
    interactions: list[Interaction] = Field(default_factory=list)
    
    # Run metadata
    model: str | None = None
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    total_duration_ms: float = 0.0
    
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def add_interaction(self, interaction: Interaction) -> None:
        interaction.sequence = len(self.interactions)
        self.interactions.append(interaction)
        if interaction.tokens_used:
            self.total_tokens += interaction.tokens_used
        if interaction.cost_usd:
            self.total_cost_usd += interaction.cost_usd
        if interaction.duration_ms:
            self.total_duration_ms += interaction.duration_ms

    def complete(self) -> None:
        self.status = CassetteStatus.COMPLETE
        self.completed_at = datetime.now(timezone.utc)

    def fail(self) -> None:
        self.status = CassetteStatus.FAILED
        self.completed_at = datetime.now(timezone.utc)

    @property
    def tool_calls(self) -> list[Interaction]:
        return [i for i in self.interactions if i.interaction_type == InteractionType.TOOL_CALL]

    @property
    def llm_calls(self) -> list[Interaction]:
        return [i for i in self.interactions if i.interaction_type == InteractionType.LLM_REQUEST]


class CassetteSummary(BaseModel):
    """Lightweight view for listing cassettes."""
    id: str
    agent_id: str
    task: str
    status: CassetteStatus
    created_at: datetime
    interaction_count: int = 0
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    tags: list[str] = Field(default_factory=list)


class DiffResult(BaseModel):
    """Result of comparing two cassettes."""
    cassette_a_id: str
    cassette_b_id: str
    identical: bool = False
    interaction_count_a: int = 0
    interaction_count_b: int = 0
    
    added: list[int] = Field(default_factory=list)
    removed: list[int] = Field(default_factory=list)
    modified: list[dict[str, Any]] = Field(default_factory=list)
    
    tool_drift: list[dict[str, str]] = Field(default_factory=list)
    token_delta: int = 0
    cost_delta: float = 0.0
