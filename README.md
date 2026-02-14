# Agent VCR

**Record, replay, and diff agent runs deterministically — OTLP-native cassettes for CI regression testing.**

A portable cassette format that pairs tool calls, model responses, retrieval snapshots, and trace graphs into a single artifact. Enables deterministic replay, behavioral diffing, and policy-based assertions for AI agents in CI/CD.

## Why This Exists

Existing agent replay tools are framework-specific (vcr-langchain, llm_recorder) or disconnected from standardized telemetry. There's no widely adopted "run cassette" spec that plugs into OpenTelemetry pipelines.

Enterprise teams running agents in production need regression tests ("did this PR change what my agent does?"), incident forensics, and compliance audits — all requiring portable, diffable recordings.

**Agent VCR fills that gap.**

## How It Works

```
Agent Run → [Recorder] → Cassette (JSON) → [Git/CI]
                                                ↓
PR Opens → [GitHub Action] → Load Golden → Diff → Pass/Fail
```

## Cassette Format

A cassette is a portable JSON artifact capturing:

```json
{
  "version": "1.0.0",
  "trace_id": "abc123...",
  "metadata": {
    "name": "customer-support-flow",
    "model": "gpt-4",
    "agent_framework": "langchain"
  },
  "interactions": [
    {
      "id": "int_1",
      "type": "llm_call",
      "duration_ms": 450,
      "request": {"prompt": "..."},
      "response": {"text": "..."}
    },
    {
      "id": "int_2",
      "type": "tool_call",
      "parent_id": "int_1",
      "request": {"tool": "search", "query": "..."},
      "response": {"results": ["..."]}
    }
  ]
}
```

### Interaction Types

| Type | Description |
|------|-------------|
| `llm_call` | Model inference call |
| `tool_call` | Tool/function invocation |
| `retrieval` | RAG/retrieval operation |
| `agent_step` | High-level reasoning step |

## Quick Start

```bash
# Install
go install github.com/nostalgicskinco/agent-vcr/cmd/agentvcr@latest

# Show cassette info
agentvcr info cassette.json

# Compare golden vs actual
agentvcr diff golden.json actual.json

# Run policy assertions
agentvcr check --no-errors --max-tools=5 --max-duration=10000 cassette.json
```

## Policy Assertions

Built-in assertions for CI gating:

| Assertion | Description |
|-----------|-------------|
| `NoErrors()` | No interactions produced errors |
| `MaxToolCalls(n)` | At most N tool calls |
| `MaxLLMCalls(n)` | At most N LLM calls |
| `MaxTotalDuration(ms)` | Total duration under threshold |
| `ToolNeverCalled(name)` | Specific tool was never invoked |

## GitHub Action

```yaml
- name: Agent VCR regression check
  run: |
    go install github.com/nostalgicskinco/agent-vcr/cmd/agentvcr@latest
    agentvcr diff cassettes/golden.json cassettes/actual.json
```

## Recording (Go SDK)

```go
import "github.com/nostalgicskinco/agent-vcr/pkg/recorder"

rec := recorder.New("my-agent-run")
rec.SetModel("gpt-4")
rec.SetTraceID(span.SpanContext().TraceID().String())

// Record interactions as they happen
rec.RecordLLMCall(request, response, durationMs, nil)
rec.RecordToolCall(parentID, toolReq, toolResp, durationMs, nil)

// Save cassette
rec.Save("cassettes/run.json")
```

## Roadmap

- [ ] Collector exporter (convert OTLP traces → cassettes automatically)
- [ ] Python SDK for recording
- [ ] Parquet output format for analytics
- [ ] Flaky-test detection and tolerance settings
- [ ] Content-aware diffing (semantic vs exact)
- [ ] Hosted artifact store with retention policies

## License

Dual-licensed: **AGPL-3.0** ([LICENSE](LICENSE)) + **Commercial** ([COMMERCIAL_LICENSE.md](COMMERCIAL_LICENSE.md))

## Part of the GenAI Infrastructure Standards Portfolio

| Project | Description |
|---------|-------------|
| [Prompt Vault Processor](https://github.com/nostalgicskinco/prompt-vault-processor) | Content offload + encryption for GenAI traces |
| [MCP Security Scanner](https://github.com/nostalgicskinco/mcp-security-scanner) | Security scanning for MCP servers |
| **[Agent VCR](https://github.com/nostalgicskinco/agent-vcr)** | Record, replay, and diff agent runs |
| [GenAI Safe Processor](https://github.com/nostalgicskinco/opentelemetry-collector-processor-genai) | Privacy-by-default redaction + cost metrics |
| [GenAI Semantic Normalizer](https://github.com/nostalgicskinco/genai-semantic-normalizer) | One schema to query all LLM traces |
