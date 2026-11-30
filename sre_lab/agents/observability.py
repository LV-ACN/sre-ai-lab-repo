"""Observability agent: finds symptom onset and attributes failing-request time to a component.

YOU BUILD THIS (Section 3) with the sre-diagnostic-agent Skill. Contract: docs/agent-contract.md.
"""
from __future__ import annotations
from .base import AgentContext, BaseAgent
from ..evidence import EvidenceStore
from ..models import EvidenceRef, Finding


class ObservabilityAgent(BaseAgent):
    name = "observability"
    category = "observability"

    @staticmethod
    def onset(store: EvidenceStore, actor: str = "observability") -> tuple[str | None, dict | None]:
        """Return (onset_ts, metric_point) for the first breach of error_rate_pct or p99_ms thresholds."""
        raise NotImplementedError("ObservabilityAgent.onset - build in Section 3")

    def investigate(self, store: EvidenceStore, ctx: AgentContext) -> Finding:
        # TODO: read only via store (actor=self.name); return exactly one Finding with verified EvidenceRefs.
        raise NotImplementedError("ObservabilityAgent.investigate - build in Section 3")
