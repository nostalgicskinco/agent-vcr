"""Test fixtures."""

import pytest
from pkg.models.cassette import Cassette, CassetteStatus, Interaction, InteractionType
from pkg.recorder.tape import TapeRecorder
import tempfile


@pytest.fixture
def tmp_cassette_dir(tmp_path):
    return str(tmp_path / "cassettes")


@pytest.fixture
def recorder(tmp_cassette_dir):
    return TapeRecorder(cassette_dir=tmp_cassette_dir)


@pytest.fixture
def sample_cassette():
    return Cassette(
        id="test-cassette-001",
        agent_id="test-agent",
        task="write an email",
        status=CassetteStatus.COMPLETE,
        model="gpt-4o",
        interactions=[
            Interaction(sequence=0, interaction_type=InteractionType.LLM_REQUEST, model="gpt-4o", messages=[{"role": "user", "content": "Draft an email"}]),
            Interaction(sequence=1, interaction_type=InteractionType.LLM_RESPONSE, model="gpt-4o", response={"content": "Here is a draft..."}, tokens_used=150, cost_usd=0.003),
            Interaction(sequence=2, interaction_type=InteractionType.TOOL_CALL, tool_name="send_email", tool_input={"to": "test@example.com", "body": "Hello"}),
            Interaction(sequence=3, interaction_type=InteractionType.TOOL_RESULT, tool_name="send_email", tool_output={"status": "sent"}),
        ],
        total_tokens=150,
        total_cost_usd=0.003,
    )
