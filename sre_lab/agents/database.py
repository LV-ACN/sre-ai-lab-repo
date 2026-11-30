"""Database agent: pool saturation, query-plan regressions, schema changes.

YOU BUILD THIS (Section 3) with the sre-diagnostic-agent Skill. Contract: docs/agent-contract.md.
"""
from __future__ import annotations
from .base import AgentContext, BaseAgent
from ..evidence import EvidenceStore
from ..models import EvidenceRef, Finding


class DatabaseAgent(BaseAgent):
    name = "database"
    category = "database"

    def investigate(self, store: EvidenceStore, ctx: AgentContext) -> Finding:
        # TODO: read only via store (actor=self.name); return exactly one Finding with verified EvidenceRefs.
        raise NotImplementedError("DatabaseAgent.investigate - build in Section 3")
