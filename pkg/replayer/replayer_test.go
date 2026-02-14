// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

package replayer

import (
	"encoding/json"
	"testing"

	"github.com/nostalgicskinco/agent-vcr/pkg/cassette"
)

func makeCassette() *cassette.Cassette {
	c := cassette.New("test")
	c.AddInteraction(cassette.Interaction{
		ID: "1", Type: cassette.TypeLLMCall, DurationMs: 200,
		Request: json.RawMessage(`{"prompt":"hello"}`),
	})
	c.AddInteraction(cassette.Interaction{
		ID: "2", Type: cassette.TypeToolCall, DurationMs: 50,
		Request: json.RawMessage(`{"tool":"search","query":"test"}`),
	})
	c.AddInteraction(cassette.Interaction{
		ID: "3", Type: cassette.TypeToolCall, DurationMs: 30,
		Request: json.RawMessage(`{"tool":"calculator","expr":"2+2"}`),
	})
	return c
}

func TestMaxToolCalls_Pass(t *testing.T) {
	c := makeCassette()
	a := MaxToolCalls(5)(c)
	if !a.Passed {
		t.Fatal("should pass: 2 tool calls <= 5")
	}
}

func TestMaxToolCalls_Fail(t *testing.T) {
	c := makeCassette()
	a := MaxToolCalls(1)(c)
	if a.Passed {
		t.Fatal("should fail: 2 tool calls > 1")
	}
}

func TestNoErrors_Pass(t *testing.T) {
	c := makeCassette()
	a := NoErrors()(c)
	if !a.Passed {
		t.Fatal("should pass: no errors")
	}
}

func TestNoErrors_Fail(t *testing.T) {
	c := makeCassette()
	c.AddInteraction(cassette.Interaction{
		ID: "4", Type: cassette.TypeLLMCall, Error: "rate limit",
	})
	a := NoErrors()(c)
	if a.Passed {
		t.Fatal("should fail: has errors")
	}
}

func TestToolNeverCalled_Pass(t *testing.T) {
	c := makeCassette()
	a := ToolNeverCalled("dangerous_delete")(c)
	if !a.Passed {
		t.Fatal("should pass: dangerous_delete not called")
	}
}

func TestToolNeverCalled_Fail(t *testing.T) {
	c := makeCassette()
	a := ToolNeverCalled("search")(c)
	if a.Passed {
		t.Fatal("should fail: search was called")
	}
}

func TestMaxTotalDuration_Pass(t *testing.T) {
	c := makeCassette()
	a := MaxTotalDuration(1000)(c)
	if !a.Passed {
		t.Fatal("should pass: 280ms <= 1000ms")
	}
}

func TestMaxTotalDuration_Fail(t *testing.T) {
	c := makeCassette()
	a := MaxTotalDuration(100)(c)
	if a.Passed {
		t.Fatal("should fail: 280ms > 100ms")
	}
}

func TestPolicy_AllPass(t *testing.T) {
	c := makeCassette()
	policy := &Policy{
		Name: "test-policy",
		Assertions: []AssertionFunc{
			NoErrors(),
			MaxToolCalls(5),
			MaxTotalDuration(5000),
		},
	}

	result := policy.Run(c)
	if !result.Passed {
		t.Fatal("all assertions should pass")
	}
	if len(result.Assertions) != 3 {
		t.Fatalf("expected 3 assertions, got %d", len(result.Assertions))
	}
}

func TestPolicy_OneFails(t *testing.T) {
	c := makeCassette()
	policy := &Policy{
		Name: "strict-policy",
		Assertions: []AssertionFunc{
			NoErrors(),
			MaxToolCalls(1), // Will fail — 2 tool calls.
		},
	}

	result := policy.Run(c)
	if result.Passed {
		t.Fatal("policy should fail")
	}
}
