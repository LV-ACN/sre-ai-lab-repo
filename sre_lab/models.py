"""Shared contracts. PROVIDED - do not change field names; tests and the report depend on them."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Literal, Optional

Kind = Literal["cause", "symptom", "consequence", "supporting", "attribution", "no_fault"]
Category = Literal["application", "infrastructure", "database", "observability", "dependency", "unknown"]


@dataclass(frozen=True)
class EvidenceRef:
    """A pointer to one record in the incident bundle. The judge re-resolves every ref."""
    source: str      # alert | deploys | app_logs | metrics | infra_events | db_stats | traces
    locator: str     # record id (L0042, E2, Q1, S1, T1, D1, pool) or "<series>@<ts>" for metrics
    excerpt: str     # short text copied from the record; must be a substring of the record


@dataclass
class Finding:
    agent: str
    hypothesis: str
    kind: Kind
    category: Category
    confidence: float                     # 0.0 - 1.0, the agent's own estimate
    evidence: list[EvidenceRef]
    first_signal: Optional[str] = None    # ISO timestamp of the earliest supporting signal
    reasoning: str = ""
    iteration: int = 1
    revised_from: Optional[str] = None    # previous hypothesis, if this is a revision

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ReEvaluationRequest:
    """What the judge sends back to one agent when it loops."""
    agent: str
    question: str
    focus: list[str] = field(default_factory=list)   # e.g. ["slow_queries", "schema_changes"]
    reason: str = ""


@dataclass
class Lesson:
    """A human-confirmed learning from a previous diagnosis. Hints only - never evidence."""
    lesson_id: str
    pattern: list[str]          # symptom tags that must all be present, e.g. ["db_pool_saturated", "recent_migration"]
    check: list[str]            # focus areas to inspect first, e.g. ["slow_queries", "schema_changes"]
    root_cause_category: str
    source_incident: str
    confirmed_by: str


@dataclass
class ProposedAction:
    """Remediation is only ever PROPOSED. Nothing in this repo executes it."""
    action: str
    target: str
    rationale: str
    risk: str
    requires_human_approval: bool = True
