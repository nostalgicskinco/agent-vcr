// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

package cassette

import (
	"encoding/json"
	"path/filepath"
	"testing"
)

func TestNewCassette(t *testing.T) {
	c := New("test-run")
	if c.Version != CurrentVersion {
		t.Fatalf("version = %s, want %s", c.Version, CurrentVersion)
	}
	if c.Metadata.Name != "test-run" {
		t.Fatalf("name = %s, want test-run", c.Metadata.Name)
	}
}

func TestAddInteraction(t *testing.T) {
	c := New("test")
	c.AddInteraction(Interaction{ID: "1", Type: TypeToolCall})
	c.AddInteraction(Interaction{ID: "2", Type: TypeLLMCall})
	c.AddInteraction(Interaction{ID: "3", Type: TypeToolCall})

	if len(c.Interactions) != 3 {
		t.Fatalf("expected 3 interactions, got %d", len(c.Interactions))
	}
}

func TestToolCalls(t *testing.T) {
	c := New("test")
	c.AddInteraction(Interaction{ID: "1", Type: TypeToolCall})
	c.AddInteraction(Interaction{ID: "2", Type: TypeLLMCall})
	c.AddInteraction(Interaction{ID: "3", Type: TypeToolCall})

	tools := c.ToolCalls()
	if len(tools) != 2 {
		t.Fatalf("expected 2 tool calls, got %d", len(tools))
	}
}

func TestLLMCalls(t *testing.T) {
	c := New("test")
	c.AddInteraction(Interaction{ID: "1", Type: TypeLLMCall})
	c.AddInteraction(Interaction{ID: "2", Type: TypeToolCall})
	c.AddInteraction(Interaction{ID: "3", Type: TypeLLMCall})
	c.AddInteraction(Interaction{ID: "4", Type: TypeRetrieval})

	llm := c.LLMCalls()
	if len(llm) != 2 {
		t.Fatalf("expected 2 LLM calls, got %d", len(llm))
	}
}

func TestSaveAndLoad(t *testing.T) {
	c := New("round-trip-test")
	c.TraceID = "abc123"
	c.Metadata.Model = "gpt-4"
	c.AddInteraction(Interaction{
		ID:         "1",
		Type:       TypeLLMCall,
		DurationMs: 500,
		Request:    json.RawMessage(`{"prompt":"hello"}`),
		Response:   json.RawMessage(`{"text":"world"}`),
	})
	c.AddInteraction(Interaction{
		ID:         "2",
		Type:       TypeToolCall,
		ParentID:   "1",
		DurationMs: 100,
		Request:    json.RawMessage(`{"tool":"search","query":"test"}`),
		Response:   json.RawMessage(`{"results":["a","b"]}`),
	})

	path := filepath.Join(t.TempDir(), "test.json")
	if err := c.Save(path); err != nil {
		t.Fatalf("Save: %v", err)
	}

	loaded, err := Load(path)
	if err != nil {
		t.Fatalf("Load: %v", err)
	}

	if loaded.Metadata.Name != "round-trip-test" {
		t.Fatal("name mismatch after load")
	}
	if loaded.TraceID != "abc123" {
		t.Fatal("trace ID mismatch")
	}
	if len(loaded.Interactions) != 2 {
		t.Fatalf("expected 2 interactions, got %d", len(loaded.Interactions))
	}
	if loaded.Interactions[1].ParentID != "1" {
		t.Fatal("parent ID mismatch")
	}
}
