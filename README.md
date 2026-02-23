# Agent VCR

[![CI](https://github.com/airblackbox/agent-vcr/actions/workflows/ci.yml/badge.svg)](https://github.com/airblackbox/agent-vcr/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://github.com/airblackbox/agent-vcr/blob/main/LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://python.org)


**A VCR for AI agents.** Record agent tool calls and LLM interactions, save them as cassettes, replay them deterministically, and diff runs to detect behavioral drift.

## Quick Start

```bash
pip install -e ".[dev]"

# Start the server
uvicorn app.server:app --port 8300

# Or use the CLI
agent-vcr list
agent-vcr show <cassette-id>
agent-vcr diff <cassette-a> <cassette-b>
```

## API

| Endpoint | Method | Description |
|---|---|---|
| `/v1/cassettes/start` | POST | Start recording a new cassette |
| `/v1/cassettes/{id}/record` | POST | Record an interaction (tool_call, llm_request, etc.) |
| `/v1/cassettes/{id}/stop` | POST | Stop recording and save cassette |
| `/v1/cassettes` | GET | List all cassettes |
| `/v1/cassettes/{id}` | GET | Get cassette with all interactions |
| `/v1/cassettes/{id}/replay` | GET | Get replay-ready view |
| `/v1/cassettes/diff` | POST | Compare two cassettes |
| `/v1/health` | GET | Health check |

## Concepts

- **Cassette** — A recording of a complete agent run (stored as JSONL)
- **Interaction** — A single event: tool_call, tool_result, llm_request, llm_response, error
- **Replay** — Plays back recorded responses for deterministic testing
- **Diff** — Compares two runs to detect behavioral drift

## Part of the AIR Platform

Agent VCR is one component of the [AIR Blackbox Gateway](https://github.com/airblackbox/gateway) ecosystem.

## License

Apache-2.0
