// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

// Package cassette defines the portable VCR cassette format for agent runs.
package cassette

import (
	"encoding/json"
	"fmt"
	"os"
	"time"
)

// Cassette is the top-level recording of an agent run.
type Cassette struct {
	// Version of the cassette format.
	Version string `json:"version"`

	// Metadata about the recording.
	Metadata Metadata `json:"metadata"`

	// TraceID is the OTel trace ID for correlation.
	TraceID string `json:"trace_id"`

	// Interactions is the ordered list of agent interactions.
	Interactions []Interaction `json:"interactions"`
}

// Metadata describes the recording context.
type Metadata struct {
	// Name is a human-readable name for this cassette.
	Name string `json:"name"`
	// RecordedAt is when the cassette was created.
	RecordedAt time.Time `json:"recorded_at"`
	// AgentFramework identifies the agent framework (e.g., "langchain", "openai-agents").
	AgentFramework string `json:"agent_framework,omitempty"`
	// Model is the LLM model used.
	Model string `json:"model,omitempty"`
	// Tags are arbitrary labels for filtering.
	Tags map[string]string `json:"tags,omitempty"`
}

// Interaction represents a single step in an agent run.
type Interaction struct {
	// ID is a unique identifier for this interaction.
	ID string `json:"id"`
	// SpanID is the OTel span ID for correlation.
	SpanID string `json:"span_id,omitempty"`
	// ParentID links to the parent interaction.
	ParentID string `json:"parent_id,omitempty"`
	// Type is the interaction type.
	Type InteractionType `json:"type"`
	// Timestamp when this interaction occurred.
	Timestamp time.Time `json:"timestamp"`
	// Duration of the interaction.
	DurationMs int64 `json:"duration_ms"`
	// Request is the input to this interaction.
	Request json.RawMessage `json:"request"`
	// Response is the output from this interaction.
	Response json.RawMessage `json:"response"`
	// Error if the interaction failed.
	Error string `json:"error,omitempty"`
	// Attributes are additional key-value pairs from the span.
	Attributes map[string]interface{} `json:"attributes,omitempty"`
}

// InteractionType categorizes the interaction.
type InteractionType string

const (
	// TypeLLMCall is a model inference call.
	TypeLLMCall InteractionType = "llm_call"
	// TypeToolCall is a tool/function invocation.
	TypeToolCall InteractionType = "tool_call"
	// TypeRetrieval is a retrieval/RAG operation.
	TypeRetrieval InteractionType = "retrieval"
	// TypeAgentStep is a high-level agent reasoning step.
	TypeAgentStep InteractionType = "agent_step"
)

// CurrentVersion is the current cassette format version.
const CurrentVersion = "1.0.0"

// New creates a new empty cassette.
func New(name string) *Cassette {
	return &Cassette{
		Version: CurrentVersion,
		Metadata: Metadata{
			Name:       name,
			RecordedAt: time.Now(),
			Tags:       make(map[string]string),
		},
		Interactions: []Interaction{},
	}
}

// AddInteraction appends an interaction to the cassette.
func (c *Cassette) AddInteraction(i Interaction) {
	c.Interactions = append(c.Interactions, i)
}

// Save writes the cassette to a JSON file.
func (c *Cassette) Save(path string) error {
	data, err := json.MarshalIndent(c, "", "  ")
	if err != nil {
		return fmt.Errorf("marshal cassette: %w", err)
	}
	return os.WriteFile(path, data, 0644)
}

// Load reads a cassette from a JSON file.
func Load(path string) (*Cassette, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("read cassette: %w", err)
	}
	var c Cassette
	if err := json.Unmarshal(data, &c); err != nil {
		return nil, fmt.Errorf("unmarshal cassette: %w", err)
	}
	return &c, nil
}

// ToolCalls returns only tool call interactions.
func (c *Cassette) ToolCalls() []Interaction {
	var calls []Interaction
	for _, i := range c.Interactions {
		if i.Type == TypeToolCall {
			calls = append(calls, i)
		}
	}
	return calls
}

// LLMCalls returns only LLM call interactions.
func (c *Cassette) LLMCalls() []Interaction {
	var calls []Interaction
	for _, i := range c.Interactions {
		if i.Type == TypeLLMCall {
			calls = append(calls, i)
		}
	}
	return calls
}
