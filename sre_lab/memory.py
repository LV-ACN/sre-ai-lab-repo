"""Lesson memory. YOU BUILD THIS (Section 5). Spec: docs/judge-spec.md (Learning)."""
from __future__ import annotations
import os
from typing import Optional
from .evidence import EvidenceStore
from .models import Lesson

MEMORY_PATH = os.environ.get("SRE_LAB_MEMORY", os.path.join(os.path.dirname(__file__), "..", "memory", "lessons.json"))


def derive_tags(store: EvidenceStore, onset: Optional[str]) -> set[str]:
    raise NotImplementedError("derive_tags - build in Section 5")


class LessonMemory:
    def __init__(self, path: str = MEMORY_PATH, enabled: bool = True):
        self.path, self.enabled = path, enabled

    def load(self) -> list[Lesson]:
        raise NotImplementedError

    def matching(self, tags: set[str]) -> list[Lesson]:
        raise NotImplementedError

    def hints_for(self, tags: set[str]) -> list[str]:
        raise NotImplementedError

    def add(self, lesson: Lesson) -> None:
        raise NotImplementedError

    def reset(self) -> None:
        if os.path.exists(self.path):
            os.remove(self.path)


def lesson_from(incident_id: str, category: str, tags: set[str], checks: list[str], confirmed_by: str) -> Lesson:
    raise NotImplementedError("lesson_from - build in Section 5")
