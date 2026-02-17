"""Comparator — diffs two cassettes to show behavioral drift."""

from __future__ import annotations

from pkg.models.cassette import Cassette, DiffResult, InteractionType


class CassetteComparator:
    """Compares two cassettes to identify behavioral drift."""

    def compare(self, a: Cassette, b: Cassette) -> DiffResult:
        result = DiffResult(
            cassette_a_id=a.id,
            cassette_b_id=b.id,
            interaction_count_a=len(a.interactions),
            interaction_count_b=len(b.interactions),
            token_delta=b.total_tokens - a.total_tokens,
            cost_delta=round(b.total_cost_usd - a.total_cost_usd, 6),
        )

        # Compare tool call sequences
        tools_a = [(i.sequence, i.tool_name) for i in a.interactions if i.interaction_type == InteractionType.TOOL_CALL]
        tools_b = [(i.sequence, i.tool_name) for i in b.interactions if i.interaction_type == InteractionType.TOOL_CALL]

        # Detect tool drift
        max_len = max(len(tools_a), len(tools_b))
        for idx in range(max_len):
            ta = tools_a[idx][1] if idx < len(tools_a) else None
            tb = tools_b[idx][1] if idx < len(tools_b) else None
            if ta != tb:
                result.tool_drift.append({
                    "index": str(idx),
                    "cassette_a": ta or "(missing)",
                    "cassette_b": tb or "(missing)",
                })

        # Compare interaction-by-interaction
        min_len = min(len(a.interactions), len(b.interactions))
        for idx in range(min_len):
            ia = a.interactions[idx]
            ib = b.interactions[idx]
            if ia.interaction_type != ib.interaction_type:
                result.modified.append({
                    "index": idx,
                    "field": "interaction_type",
                    "a": ia.interaction_type.value,
                    "b": ib.interaction_type.value,
                })
            elif ia.interaction_type == InteractionType.TOOL_CALL and ia.tool_name != ib.tool_name:
                result.modified.append({
                    "index": idx,
                    "field": "tool_name",
                    "a": ia.tool_name,
                    "b": ib.tool_name,
                })
            elif ia.interaction_type == InteractionType.LLM_RESPONSE:
                if ia.tokens_used != ib.tokens_used:
                    result.modified.append({
                        "index": idx,
                        "field": "tokens_used",
                        "a": str(ia.tokens_used),
                        "b": str(ib.tokens_used),
                    })

        # Additions/removals
        if len(b.interactions) > len(a.interactions):
            result.added = list(range(len(a.interactions), len(b.interactions)))
        elif len(a.interactions) > len(b.interactions):
            result.removed = list(range(len(b.interactions), len(a.interactions)))

        result.identical = (
            len(result.modified) == 0
            and len(result.added) == 0
            and len(result.removed) == 0
            and len(result.tool_drift) == 0
        )

        return result
