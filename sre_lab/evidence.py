"""Read-only access to an incident bundle. PROVIDED - stable platform code, do not modify."""
from __future__ import annotations
import copy, json, os
from datetime import datetime
from typing import Any, Optional
from .models import EvidenceRef
from .guard import ActionGuard

INCIDENTS_DIR = os.environ.get("SRE_LAB_INCIDENTS", os.path.join(os.path.dirname(__file__), "..", "incidents"))
SOURCES = ("alert", "deploys", "app_logs", "metrics", "infra_events", "db_stats", "traces")


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class EvidenceStore:
    """Every method is a read. Returned objects are deep copies, so agents cannot mutate the bundle."""

    def __init__(self, incident_id: str, guard: Optional[ActionGuard] = None, root: str = INCIDENTS_DIR):
        self.incident_id = incident_id
        self.path = os.path.join(root, incident_id)
        if not os.path.isdir(self.path):
            raise FileNotFoundError(f"Unknown incident {incident_id} (looked in {self.path})")
        self.guard = guard or ActionGuard()
        self._cache: dict[str, Any] = {}

    # ---- internal
    def _load(self, source: str) -> Any:
        if source not in self._cache:
            if source == "app_logs":
                with open(os.path.join(self.path, "app_logs.jsonl"), encoding="utf-8") as f:
                    self._cache[source] = [json.loads(line) for line in f if line.strip()]
            else:
                with open(os.path.join(self.path, f"{source}.json"), encoding="utf-8") as f:
                    self._cache[source] = json.load(f)
        return copy.deepcopy(self._cache[source])

    def _read(self, tool: str, actor: str, source: str) -> Any:
        self.guard.check(tool, actor=actor, target=f"{self.incident_id}/{source}")
        return self._load(source)

    # ---- read tools (names match the guard allow-list and the MCP server)
    def get_alert(self, actor: str = "unknown") -> dict:
        return self._read("get_alert", actor, "alert")

    def get_deploys(self, actor: str = "unknown") -> list[dict]:
        return self._read("get_deploys", actor, "deploys")

    def get_logs(self, actor: str = "unknown", level: Optional[str] = None, contains: Optional[str] = None) -> list[dict]:
        rows = self._read("get_logs", actor, "app_logs")
        if level:
            rows = [r for r in rows if r["level"] == level.upper()]
        if contains:
            rows = [r for r in rows if contains.lower() in r["msg"].lower()]
        return rows

    def get_metrics(self, actor: str = "unknown") -> dict:
        return self._read("get_metrics", actor, "metrics")

    def get_infra_events(self, actor: str = "unknown") -> list[dict]:
        return self._read("get_infra_events", actor, "infra_events")

    def get_db_stats(self, actor: str = "unknown") -> dict:
        return self._read("get_db_stats", actor, "db_stats")

    def get_traces(self, actor: str = "unknown") -> list[dict]:
        return self._read("get_traces", actor, "traces")

    # ---- evidence resolution (used by the judge to validate citations)
    def resolve(self, ref: EvidenceRef) -> Optional[dict]:
        """Return the record an EvidenceRef points at, or None if it does not exist."""
        if ref.source not in SOURCES:
            return None
        data = self._load(ref.source)
        if ref.source == "alert":
            return data
        if ref.source == "metrics":
            if "@" not in ref.locator:
                return None
            name, at = ref.locator.split("@", 1)
            for p in data["series"].get(name, []):
                if p["ts"] == at:
                    return {"series": name, **p}
            return None
        if ref.source == "db_stats":
            if ref.locator == "pool":
                return data["pool"]
            for coll in ("slow_queries", "schema_changes"):
                for r in data[coll]:
                    if r["id"] == ref.locator:
                        return r
            return None
        for r in data:
            if r.get("id") == ref.locator:
                return r
        return None

    def verify(self, ref: EvidenceRef) -> bool:
        rec = self.resolve(ref)
        return rec is not None and ref.excerpt.strip() != "" and ref.excerpt in json.dumps(rec)
