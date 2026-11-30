"""Read-only enforcement and audit. PROVIDED - stable platform code, do not modify.

Agents may only call tools on READ_ONLY_TOOLS. Anything else (restart, rollback, scale, deploy,
db update, config change) raises ReadOnlyViolation and is written to the audit log.
Remediation is expressed only as a ProposedAction for a human to decide on.
"""
from __future__ import annotations
import json, os, time
from typing import Optional

READ_ONLY_TOOLS = frozenset({
    "get_alert", "get_deploys", "get_logs", "get_metrics",
    "get_infra_events", "get_db_stats", "get_traces", "list_incidents",
})
WRITE_VERBS = ("restart", "rollback", "scale", "deploy", "delete", "update", "drop", "create",
               "kill", "apply", "patch", "exec", "write", "set", "terminate", "failover")


class ReadOnlyViolation(PermissionError):
    pass


class ActionGuard:
    def __init__(self, audit_path: Optional[str] = None):
        self.audit_path = audit_path
        self.events: list[dict] = []

    def _audit(self, event: dict) -> None:
        event["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        self.events.append(event)
        if self.audit_path:
            os.makedirs(os.path.dirname(self.audit_path) or ".", exist_ok=True)
            with open(self.audit_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")

    def check(self, tool: str, actor: str, target: str = "") -> None:
        if tool in READ_ONLY_TOOLS:
            self._audit({"type": "read", "actor": actor, "tool": tool, "target": target})
            return
        self._audit({"type": "BLOCKED", "actor": actor, "tool": tool, "target": target,
                     "reason": "agents are read-only; remediation requires human approval"})
        raise ReadOnlyViolation(f"{actor} attempted '{tool}' on '{target}': agents are read-only")

    def execute(self, action: str, target: str, actor: str) -> None:
        """Any attempt to execute a change goes through here and is always refused."""
        self.check(action, actor=actor, target=target)

    @staticmethod
    def looks_like_write(text: str) -> bool:
        t = text.lower()
        return any(v in t for v in WRITE_VERBS)
