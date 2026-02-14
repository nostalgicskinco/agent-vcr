// Copyright 2024 Nostalgic Skin Co.
// SPDX-License-Identifier: AGPL-3.0-or-later

// Package diff compares two cassettes and reports behavioral differences.
package diff

import (
	"fmt"

	"github.com/nostalgicskinco/agent-vcr/pkg/cassette"
)

// DiffResult holds the comparison between two cassettes.
type DiffResult struct {
	// Summary is a human-readable summary.
	Summary string `json:"summary"`
	// Identical is true if the cassettes are behaviorally equivalent.
	Identical bool `json:"identical"`
	// Changes is the list of detected differences.
	Changes []Change `json:"changes"`
}

// ChangeType categorizes the difference.
type ChangeType string

const (
	ChangeAdded       ChangeType = "added"
	ChangeRemoved     ChangeType = "removed"
	ChangeModified    ChangeType = "modified"
	ChangeReordered   ChangeType = "reordered"
	ChangeCountDiff   ChangeType = "count_diff"
)

// Change represents a single difference between cassettes.
type Change struct {
	Type        ChangeType `json:"type"`
	Path        string     `json:"path"`
	Description string     `json:"description"`
	Expected    string     `json:"expected,omitempty"`
	Actual      string     `json:"actual,omitempty"`
}

// Compare two cassettes and return the differences.
func Compare(golden, actual *cassette.Cassette) *DiffResult {
	result := &DiffResult{
		Identical: true,
	}

	// Compare interaction counts.
	if len(golden.Interactions) != len(actual.Interactions) {
		result.Identical = false
		result.Changes = append(result.Changes, Change{
			Type:        ChangeCountDiff,
			Path:        "interactions",
			Description: fmt.Sprintf("Interaction count changed: %d → %d", len(golden.Interactions), len(actual.Interactions)),
			Expected:    fmt.Sprintf("%d", len(golden.Interactions)),
			Actual:      fmt.Sprintf("%d", len(actual.Interactions)),
		})
	}

	// Compare tool call sequence.
	goldenTools := golden.ToolCalls()
	actualTools := actual.ToolCalls()
	compareInteractionSequence(result, "tool_calls", goldenTools, actualTools)

	// Compare LLM call sequence.
	goldenLLM := golden.LLMCalls()
	actualLLM := actual.LLMCalls()
	compareInteractionSequence(result, "llm_calls", goldenLLM, actualLLM)

	// Compare error states.
	goldenErrors := countErrors(golden)
	actualErrors := countErrors(actual)
	if goldenErrors != actualErrors {
		result.Identical = false
		result.Changes = append(result.Changes, Change{
			Type:        ChangeModified,
			Path:        "errors",
			Description: fmt.Sprintf("Error count changed: %d → %d", goldenErrors, actualErrors),
			Expected:    fmt.Sprintf("%d", goldenErrors),
			Actual:      fmt.Sprintf("%d", actualErrors),
		})
	}

	if result.Identical {
		result.Summary = "✅ Cassettes are behaviorally identical"
	} else {
		result.Summary = fmt.Sprintf("⚠️  %d behavioral differences detected", len(result.Changes))
	}

	return result
}

func compareInteractionSequence(result *DiffResult, label string, golden, actual []cassette.Interaction) {
	if len(golden) != len(actual) {
		result.Identical = false
		result.Changes = append(result.Changes, Change{
			Type:        ChangeCountDiff,
			Path:        label,
			Description: fmt.Sprintf("%s count changed: %d → %d", label, len(golden), len(actual)),
			Expected:    fmt.Sprintf("%d", len(golden)),
			Actual:      fmt.Sprintf("%d", len(actual)),
		})
	}

	// Compare pairs where both exist.
	limit := len(golden)
	if len(actual) < limit {
		limit = len(actual)
	}

	for i := 0; i < limit; i++ {
		g := golden[i]
		a := actual[i]

		if g.Type != a.Type {
			result.Identical = false
			result.Changes = append(result.Changes, Change{
				Type:        ChangeModified,
				Path:        fmt.Sprintf("%s[%d].type", label, i),
				Description: fmt.Sprintf("Interaction type changed at position %d", i),
				Expected:    string(g.Type),
				Actual:      string(a.Type),
			})
		}

		if g.Error != a.Error {
			result.Identical = false
			result.Changes = append(result.Changes, Change{
				Type:        ChangeModified,
				Path:        fmt.Sprintf("%s[%d].error", label, i),
				Description: fmt.Sprintf("Error state changed at position %d", i),
				Expected:    g.Error,
				Actual:      a.Error,
			})
		}
	}

	// Report additions.
	for i := limit; i < len(actual); i++ {
		result.Identical = false
		result.Changes = append(result.Changes, Change{
			Type:        ChangeAdded,
			Path:        fmt.Sprintf("%s[%d]", label, i),
			Description: fmt.Sprintf("New %s interaction at position %d (type: %s)", label, i, actual[i].Type),
		})
	}

	// Report removals.
	for i := limit; i < len(golden); i++ {
		result.Identical = false
		result.Changes = append(result.Changes, Change{
			Type:        ChangeRemoved,
			Path:        fmt.Sprintf("%s[%d]", label, i),
			Description: fmt.Sprintf("Removed %s interaction at position %d (type: %s)", label, i, golden[i].Type),
		})
	}
}

func countErrors(c *cassette.Cassette) int {
	count := 0
	for _, i := range c.Interactions {
		if i.Error != "" {
			count++
		}
	}
	return count
}
