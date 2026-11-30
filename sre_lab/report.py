"""Consolidated output. YOU BUILD THIS (Section 6). Spec: docs/judge-spec.md (Report)."""
from __future__ import annotations
from .evidence import EvidenceStore
from .loop import Diagnosis
from .models import ProposedAction


def confidence_label(score: float) -> str:
    return "High" if score >= 0.8 else "Medium" if score >= 0.6 else "Low"


def recommend(dx: Diagnosis, store: EvidenceStore) -> tuple[list[str], list[ProposedAction]]:
    """Return (read-only verification steps, proposed actions that require human approval)."""
    raise NotImplementedError("recommend - build in Section 6")


def build(dx: Diagnosis, store: EvidenceStore) -> dict:
    """Keys used by the CLI: incident_id, status, root_cause_category, probable_root_cause, confidence,
    supporting_evidence, conflicts, recommended_next_steps, human_decision (None until the human decides)."""
    raise NotImplementedError("build - build in Section 6")


def to_markdown(r: dict) -> str:
    raise NotImplementedError("to_markdown - build in Section 6")
