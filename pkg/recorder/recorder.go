// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

// Package recorder captures agent interactions into a cassette.
package recorder

import (
	"encoding/json"
	"fmt"
	"sync"
	"time"

	"github.com/nostalgicskinco/agent-vcr/pkg/cassette"
)

// Recorder captures agent interactions into a cassette.
type Recorder struct {
	cassette *cassette.Cassette
	mu       sync.Mutex
	counter  int
}

// New creates a new recorder.
func New(name string) *Recorder {
	return &Recorder{
		cassette: cassette.New(name),
	}
}

// SetTraceID sets the OTel trace ID for the recording.
func (r *Recorder) SetTraceID(traceID string) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.cassette.TraceID = traceID
}

// SetModel sets the model metadata.
func (r *Recorder) SetModel(model string) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.cassette.Metadata.Model = model
}

// SetFramework sets the agent framework metadata.
func (r *Recorder) SetFramework(framework string) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.cassette.Metadata.AgentFramework = framework
}

// RecordLLMCall records an LLM inference call.
func (r *Recorder) RecordLLMCall(request, response interface{}, durationMs int64, err error) string {
	return r.record(cassette.TypeLLMCall, "", request, response, durationMs, err, nil)
}

// RecordToolCall records a tool/function invocation.
func (r *Recorder) RecordToolCall(parentID string, request, response interface{}, durationMs int64, err error) string {
	return r.record(cassette.TypeToolCall, parentID, request, response, durationMs, err, nil)
}

// RecordRetrieval records a retrieval/RAG operation.
func (r *Recorder) RecordRetrieval(parentID string, request, response interface{}, durationMs int64, err error) string {
	return r.record(cassette.TypeRetrieval, parentID, request, response, durationMs, err, nil)
}

// RecordAgentStep records a high-level agent reasoning step.
func (r *Recorder) RecordAgentStep(request, response interface{}, durationMs int64, attrs map[string]interface{}) string {
	return r.record(cassette.TypeAgentStep, "", request, response, durationMs, nil, attrs)
}

func (r *Recorder) record(
	iType cassette.InteractionType,
	parentID string,
	request, response interface{},
	durationMs int64,
	err error,
	attrs map[string]interface{},
) string {
	r.mu.Lock()
	defer r.mu.Unlock()

	r.counter++
	id := fmt.Sprintf("int_%d", r.counter)

	reqJSON, _ := json.Marshal(request)
	respJSON, _ := json.Marshal(response)

	interaction := cassette.Interaction{
		ID:         id,
		ParentID:   parentID,
		Type:       iType,
		Timestamp:  time.Now(),
		DurationMs: durationMs,
		Request:    reqJSON,
		Response:   respJSON,
		Attributes: attrs,
	}

	if err != nil {
		interaction.Error = err.Error()
	}

	r.cassette.AddInteraction(interaction)
	return id
}

// Save writes the recorded cassette to disk.
func (r *Recorder) Save(path string) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	return r.cassette.Save(path)
}

// Cassette returns the current cassette (read-only snapshot).
func (r *Recorder) Cassette() *cassette.Cassette {
	r.mu.Lock()
	defer r.mu.Unlock()
	return r.cassette
}
