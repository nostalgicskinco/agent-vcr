"""Test tape recorder."""

import pytest
from pkg.recorder.tape import TapeRecorder


class TestTapeRecorder:
    def test_start_and_stop(self, recorder):
        cid = recorder.start_recording(agent_id="agent-1", task="test")
        assert cid.startswith("vcr-")
        cassette = recorder.stop_recording(cid)
        assert cassette.status.value == "complete"

    def test_record_tool_call(self, recorder):
        cid = recorder.start_recording(agent_id="agent-1", task="test")
        recorder.record_tool_call(cid, tool_name="search", tool_input={"q": "hello"})
        cassette = recorder.stop_recording(cid)
        assert len(cassette.interactions) == 1
        assert cassette.interactions[0].tool_name == "search"

    def test_record_llm_exchange(self, recorder):
        cid = recorder.start_recording(agent_id="agent-1", task="test")
        recorder.record_llm_request(cid, model="gpt-4o", messages=[{"role": "user", "content": "hi"}])
        recorder.record_llm_response(cid, model="gpt-4o", response={"content": "hello"}, tokens_used=20, cost_usd=0.001)
        cassette = recorder.stop_recording(cid)
        assert len(cassette.interactions) == 2
        assert cassette.total_tokens == 20

    def test_save_and_load(self, recorder):
        cid = recorder.start_recording(agent_id="agent-1", task="save-test")
        recorder.record_tool_call(cid, tool_name="read_file", tool_input={"path": "/tmp/test"}, tool_output="contents")
        recorder.stop_recording(cid)
        loaded = recorder.load_cassette(cid)
        assert loaded is not None
        assert loaded.task == "save-test"
        assert len(loaded.interactions) == 1

    def test_list_cassettes(self, recorder):
        cid = recorder.start_recording(agent_id="agent-1", task="list-test")
        recorder.stop_recording(cid)
        cassettes = recorder.list_cassettes()
        assert len(cassettes) >= 1

    def test_record_error(self, recorder):
        cid = recorder.start_recording(agent_id="agent-1", task="error-test")
        recorder.record_error(cid, error_type="timeout", error_message="Request timed out")
        cassette = recorder.stop_recording(cid, failed=True)
        assert cassette.status.value == "failed"
        assert len(cassette.interactions) == 1

    def test_invalid_cassette_raises(self, recorder):
        with pytest.raises(ValueError):
            recorder.record_tool_call("fake-id", tool_name="x", tool_input={})
