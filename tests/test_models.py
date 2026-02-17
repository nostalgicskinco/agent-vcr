"""Test cassette models."""

from pkg.models.cassette import Cassette, CassetteStatus, Interaction, InteractionType


class TestCassette:
    def test_create(self):
        c = Cassette(id="test", agent_id="agent-1", task="test task")
        assert c.status == CassetteStatus.RECORDING
        assert len(c.interactions) == 0

    def test_add_interaction(self):
        c = Cassette(id="test", agent_id="agent-1", task="task")
        c.add_interaction(Interaction(interaction_type=InteractionType.TOOL_CALL, tool_name="search", tokens_used=10, cost_usd=0.001))
        assert len(c.interactions) == 1
        assert c.total_tokens == 10
        assert c.total_cost_usd == 0.001

    def test_complete(self):
        c = Cassette(id="test", agent_id="agent-1", task="task")
        c.complete()
        assert c.status == CassetteStatus.COMPLETE
        assert c.completed_at is not None

    def test_fail(self):
        c = Cassette(id="test", agent_id="agent-1", task="task")
        c.fail()
        assert c.status == CassetteStatus.FAILED

    def test_tool_calls_filter(self, sample_cassette):
        assert len(sample_cassette.tool_calls) == 1
        assert sample_cassette.tool_calls[0].tool_name == "send_email"

    def test_llm_calls_filter(self, sample_cassette):
        assert len(sample_cassette.llm_calls) == 1
