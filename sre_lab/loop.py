"""Adaptive multi-agent loop. YOU BUILD THIS (Section 5). Spec: docs/judge-spec.md (Loop)."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .guard import ActionGuard
from .judge import JudgeDecision
from .memory import LessonMemory
from .models import Finding

MAX_ITERATIONS = 3   # hard bound - do not raise


@dataclass
class Diagnosis:
    incident_id: str
    status: str                       # converged | escalated_low_confidence
    onset: Optional[str]
    tags: list[str]
    hints: list[str]
    iterations: list[JudgeDecision] = field(default_factory=list)
    findings_by_iteration: list[list[Finding]] = field(default_factory=list)
    checks_that_resolved: list[str] = field(default_factory=list)

    @property
    def final(self) -> JudgeDecision:
        return self.iterations[-1]


def run_diagnosis(incident_id: str, memory: Optional[LessonMemory] = None, max_iterations: int = MAX_ITERATIONS,
                  guard: Optional[ActionGuard] = None) -> Diagnosis:
    """Observe -> Diagnose -> Collaborate -> Judge -> Adaptive loop -> Final diagnosis (human decides in the CLI)."""
    raise NotImplementedError("run_diagnosis - build in Section 5")
