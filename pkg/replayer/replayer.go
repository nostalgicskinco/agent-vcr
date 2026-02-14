// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

// Package replayer replays cassettes and produces assertions.
package replayer

import (
	"fmt"

	"github.com/nostalgicskinco/agent-vcr/pkg/cassette"
)

// Assertion defines a behavioral check on a cassette.
type Assertion struct {
	// Name describes the assertion.
	Name string `json:"name"`
	// Passed indicates whether the assertion succeeded.
	Passed bool `json:"passed"`
	// Message provides details on failure.
	Message string `json:"message,omitempty"`
}

// AssertionFunc is a function that checks a cassette and returns pass/fail.
type AssertionFunc func(c *cassette.Cassette) Assertion

// Policy is a set of assertions to run against a cassette.
type Policy struct {
	Name       string
	Assertions []AssertionFunc
}

// Result is the output of running a policy against a cassette.
type Result struct {
	PolicyName string      `json:"policy_name"`
	Passed     bool        `json:"passed"`
	Assertions []Assertion `json:"assertions"`
}

// Run executes a policy against a cassette.
func (p *Policy) Run(c *cassette.Cassette) *Result {
	result := &Result{
		PolicyName: p.Name,
		Passed:     true,
	}

	for _, fn := range p.Assertions {
		a := fn(c)
		result.Assertions = append(result.Assertions, a)
		if !a.Passed {
			result.Passed = false
		}
	}

	return result
}

// --- Built-in assertion functions ---

// MaxToolCalls asserts the total number of tool calls is at most n.
func MaxToolCalls(n int) AssertionFunc {
	return func(c *cassette.Cassette) Assertion {
		count := len(c.ToolCalls())
		passed := count <= n
		msg := ""
		if !passed {
			msg = fmt.Sprintf("expected at most %d tool calls, got %d", n, count)
		}
		return Assertion{
			Name:    fmt.Sprintf("max_tool_calls <= %d", n),
			Passed:  passed,
			Message: msg,
		}
	}
}

// NoErrors asserts no interactions produced errors.
func NoErrors() AssertionFunc {
	return func(c *cassette.Cassette) Assertion {
		for _, i := range c.Interactions {
			if i.Error != "" {
				return Assertion{
					Name:    "no_errors",
					Passed:  false,
					Message: fmt.Sprintf("interaction %s had error: %s", i.ID, i.Error),
				}
			}
		}
		return Assertion{Name: "no_errors", Passed: true}
	}
}

// ToolNeverCalled asserts a specific tool was never invoked.
func ToolNeverCalled(toolName string) AssertionFunc {
	return func(c *cassette.Cassette) Assertion {
		for _, i := range c.ToolCalls() {
			if string(i.Request) != "" {
				// Simple check: look for tool name in the request JSON.
				if contains(string(i.Request), toolName) {
					return Assertion{
						Name:    fmt.Sprintf("tool_never_called(%s)", toolName),
						Passed:  false,
						Message: fmt.Sprintf("tool %q was called in interaction %s", toolName, i.ID),
					}
				}
			}
		}
		return Assertion{
			Name:   fmt.Sprintf("tool_never_called(%s)", toolName),
			Passed: true,
		}
	}
}

// MaxTotalDuration asserts the total run duration is at most maxMs milliseconds.
func MaxTotalDuration(maxMs int64) AssertionFunc {
	return func(c *cassette.Cassette) Assertion {
		var total int64
		for _, i := range c.Interactions {
			total += i.DurationMs
		}
		passed := total <= maxMs
		msg := ""
		if !passed {
			msg = fmt.Sprintf("total duration %dms exceeds max %dms", total, maxMs)
		}
		return Assertion{
			Name:    fmt.Sprintf("max_duration <= %dms", maxMs),
			Passed:  passed,
			Message: msg,
		}
	}
}

// MaxLLMCalls asserts the number of LLM calls is at most n.
func MaxLLMCalls(n int) AssertionFunc {
	return func(c *cassette.Cassette) Assertion {
		count := len(c.LLMCalls())
		passed := count <= n
		msg := ""
		if !passed {
			msg = fmt.Sprintf("expected at most %d LLM calls, got %d", n, count)
		}
		return Assertion{
			Name:    fmt.Sprintf("max_llm_calls <= %d", n),
			Passed:  passed,
			Message: msg,
		}
	}
}

func contains(s, substr string) bool {
	return len(s) >= len(substr) && (s == substr || len(substr) == 0 ||
		(len(s) > 0 && len(substr) > 0 && searchString(s, substr)))
}

func searchString(s, substr string) bool {
	for i := 0; i <= len(s)-len(substr); i++ {
		if s[i:i+len(substr)] == substr {
			return true
		}
	}
	return false
}
