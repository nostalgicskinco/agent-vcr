// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

package diff

import (
	"testing"

	"github.com/nostalgicskinco/agent-vcr/pkg/cassette"
)

func TestIdenticalCassettes(t *testing.T) {
	c1 := cassette.New("test")
	c1.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeLLMCall})
	c1.AddInteraction(cassette.Interaction{ID: "2", Type: cassette.TypeToolCall})

	c2 := cassette.New("test")
	c2.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeLLMCall})
	c2.AddInteraction(cassette.Interaction{ID: "2", Type: cassette.TypeToolCall})

	result := Compare(c1, c2)
	if !result.Identical {
		t.Fatalf("expected identical, got %d changes: %v", len(result.Changes), result.Changes)
	}
}

func TestDifferentInteractionCounts(t *testing.T) {
	c1 := cassette.New("golden")
	c1.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeLLMCall})

	c2 := cassette.New("actual")
	c2.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeLLMCall})
	c2.AddInteraction(cassette.Interaction{ID: "2", Type: cassette.TypeToolCall})

	result := Compare(c1, c2)
	if result.Identical {
		t.Fatal("expected differences")
	}
}

func TestDifferentErrorStates(t *testing.T) {
	c1 := cassette.New("golden")
	c1.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeLLMCall})

	c2 := cassette.New("actual")
	c2.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeLLMCall, Error: "timeout"})

	result := Compare(c1, c2)
	if result.Identical {
		t.Fatal("expected error state difference")
	}

	foundErrorChange := false
	for _, c := range result.Changes {
		if c.Path == "errors" || c.Type == ChangeModified {
			foundErrorChange = true
		}
	}
	if !foundErrorChange {
		t.Fatal("expected error-related change")
	}
}

func TestToolCallSequenceChange(t *testing.T) {
	c1 := cassette.New("golden")
	c1.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeToolCall})
	c1.AddInteraction(cassette.Interaction{ID: "2", Type: cassette.TypeToolCall})

	c2 := cassette.New("actual")
	c2.AddInteraction(cassette.Interaction{ID: "1", Type: cassette.TypeToolCall})
	// Missing second tool call.

	result := Compare(c1, c2)
	if result.Identical {
		t.Fatal("expected tool call sequence difference")
	}
}
