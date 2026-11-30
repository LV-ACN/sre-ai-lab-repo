"""Application agent: recent releases, error signatures, and (when asked) where request time goes.

YOU BUILD THIS (Section 3) with the sre-diagnostic-agent Skill. Contract: docs/agent-contract.md.
"""
from __future__ import annotations
from .base import AgentContext, BaseAgent
from ..evidence import EvidenceStore
from ..models import EvidenceRef, Finding


class ApplicationAgent(BaseAgent):
    name = "application"
    category = "application"

    def investigate(self, store: EvidenceStore, ctx: AgentContext) -> Finding:
        # TODO: read only via store (actor=self.name); return exactly one Finding with verified EvidenceRefs.
        raise NotImplementedError("ApplicationAgent.investigate - build in Section 3")
