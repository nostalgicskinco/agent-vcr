"""Test replay player."""

from pkg.models.cassette import InteractionType
from pkg.player.replay import ReplayPlayer


class TestReplayPlayer:
    def test_iterate_interactions(self, sample_cassette):
        player = ReplayPlayer(sample_cassette)
        interactions = []
        while not player.is_complete:
            interactions.append(player.next_interaction())
        assert len(interactions) == 4

    def test_progress(self, sample_cassette):
        player = ReplayPlayer(sample_cassette)
        assert player.progress == 0.0
        player.next_interaction()
        assert player.progress == 0.25

    def test_get_tool_response(self, sample_cassette):
        player = ReplayPlayer(sample_cassette)
        resp = player.get_tool_response("send_email")
        assert resp == {"status": "sent"}

    def test_get_llm_response(self, sample_cassette):
        player = ReplayPlayer(sample_cassette)
        resp = player.get_llm_response()
        assert resp["content"] == "Here is a draft..."

    def test_reset(self, sample_cassette):
        player = ReplayPlayer(sample_cassette)
        player.next_interaction()
        player.next_interaction()
        player.reset()
        assert player.progress == 0.0
        assert player.remaining == 4
