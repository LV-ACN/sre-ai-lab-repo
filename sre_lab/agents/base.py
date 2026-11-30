"""Agent contract. PROVIDED - every specialist agent implements investigate()."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Optional
from ..evidence import EvidenceStore, parse_ts
from ..models import Finding, ReEvaluationRequest


@dataclass
class AgentContext:
    iteration: int = 1
    onset: Optional[str] = None                      # symptom onset found by the Observability agent
    request: Optional[ReEvaluationRequest] = None    # the judge's question for THIS agent, if it looped
    peers: list[Finding] = field(default_factory=list)       # other agents' latest findings (collaborate)
    previous: Optional[Finding] = None               # this agent's own finding from the last iteration
    hints: list[str] = field(default_factory=list)   # focus areas suggested by human-confirmed lessons

    def wants(self, *focus: str) -> bool:
        """True if the judge or a lesson asked this agent to look at any of these focus areas."""
        asked = set(self.hints) | set(self.request.focus if self.request else [])
        return any(f in asked for f in focus)


class BaseAgent:
    name = "base"
    category = "unknown"

    def investigate(self, store: EvidenceStore, ctx: AgentContext) -> Finding:  # pragma: no cover
        raise NotImplementedError

    # helpers shared by all agents
    @staticmethod
    def within(ts: str, start: str, minutes_before: int = 30, minutes_after: int = 15) -> bool:
        t, s = parse_ts(ts), parse_ts(start)
        return s - timedelta(minutes=minutes_before) <= t <= s + timedelta(minutes=minutes_after)

    @staticmethod
    def hhmm(ts: Optional[str]) -> str:
        return ts[11:16] if ts else "?"
