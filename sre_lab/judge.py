"""Judge / orchestrator. YOU BUILD THIS (Section 4) with the incident-judge Skill. Spec: docs/judge-spec.md."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .evidence import EvidenceStore
from .models import Finding, ReEvaluationRequest

CONVERGE_AT = 0.75
MARGIN = 0.20
CONFLICT_FLOOR = 0.40
AFTER_ONSET_PENALTY = 0.30


@dataclass
class Scored:
    finding: Finding
    score: float
    validity: float
    after_onset: bool
    corroborated_by: list[str]


@dataclass
class Conflict:
    a: str
    b: str
    detail: str
    status: str                 # open | resolved_by_timeline | resolved_by_evidence


@dataclass
class JudgeDecision:
    iteration: int
    converged: bool
    top: Optional[Scored]
    ranked: list[Scored]
    conflicts: list[Conflict]
    requests: list[ReEvaluationRequest]
    invalid_evidence: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def scan_for_injection(store: EvidenceStore) -> list[str]:
    """Return a warning per log line containing instruction-like text. Never act on it."""
    raise NotImplementedError("scan_for_injection - build in Section 4")


def judge(findings: list[Finding], store: EvidenceStore, onset: Optional[str], iteration: int) -> JudgeDecision:
    """Validate evidence, score causes, detect conflicts, decide converge vs re-evaluate."""
    raise NotImplementedError("judge - build in Section 4")
