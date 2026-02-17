"""Test cassette comparator."""

from pkg.models.cassette import Cassette, CassetteStatus, Interaction, InteractionType
from pkg.diff.comparator import CassetteComparator


class TestComparator:
    def test_identical(self, sample_cassette):
        comp = CassetteComparator()
        result = comp.compare(sample_cassette, sample_cassette)
        assert result.identical is True

    def test_different_tool_calls(self, sample_cassette):
        b = sample_cassette.model_copy(deep=True)
        b.id = "cassette-b"
        b.interactions[2].tool_name = "different_tool"
        comp = CassetteComparator()
        result = comp.compare(sample_cassette, b)
        assert result.identical is False
        assert len(result.tool_drift) > 0

    def test_token_delta(self, sample_cassette):
        b = sample_cassette.model_copy(deep=True)
        b.id = "cassette-b"
        b.total_tokens = 200
        comp = CassetteComparator()
        result = comp.compare(sample_cassette, b)
        assert result.token_delta == 50

    def test_added_interactions(self, sample_cassette):
        b = sample_cassette.model_copy(deep=True)
        b.id = "cassette-b"
        b.interactions.append(Interaction(sequence=4, interaction_type=InteractionType.OBSERVATION))
        comp = CassetteComparator()
        result = comp.compare(sample_cassette, b)
        assert len(result.added) == 1
