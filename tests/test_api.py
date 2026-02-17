"""Test API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.server import app


client = TestClient(app)


class TestHealth:
    def test_health(self):
        resp = client.get("/v1/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestRecordingFlow:
    def test_full_recording_lifecycle(self):
        # Start recording
        resp = client.post("/v1/cassettes/start", json={"agent_id": "test-agent", "task": "api-test"})
        assert resp.status_code == 200
        cid = resp.json()["cassette_id"]

        # Record interactions
        client.post(f"/v1/cassettes/{cid}/record", json={
            "interaction_type": "tool_call",
            "tool_name": "search",
            "tool_input": {"q": "test"},
        })
        client.post(f"/v1/cassettes/{cid}/record", json={
            "interaction_type": "llm_request",
            "model": "gpt-4o",
            "messages": [{"role": "user", "content": "hi"}],
        })

        # Stop recording
        resp = client.post(f"/v1/cassettes/{cid}/stop", json={})
        assert resp.status_code == 200
        assert resp.json()["status"] == "complete"

    def test_list_cassettes(self):
        resp = client.get("/v1/cassettes")
        assert resp.status_code == 200
