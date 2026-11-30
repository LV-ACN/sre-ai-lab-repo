"""STYLE REFERENCE ONLY - a fictitious CDN edge agent. It does not run against this repo's incidents.

Copy the conventions, not the domain:
  * read only through the store, always with actor=self.name
  * cheap checks first; deeper checks only when ctx.wants(...) is true
  * classify honestly with `kind`; `cause` needs a causal chain
  * excerpts copied verbatim; first_signal = earliest supporting timestamp
  * revisions record revised_from; remediation is never executed here
"""
from sre_lab.agents.base import AgentContext, BaseAgent
from sre_lab.models import EvidenceRef, Finding


class CdnEdgeAgent(BaseAgent):
    name = "cdn"
    category = "dependency"

    def investigate(self, store, ctx: AgentContext) -> Finding:
        edge = store.get_cdn_stats(actor=self.name)          # fictitious read tool
        hit_ratio = edge["cache_hit_ratio"]
        ref = EvidenceRef("cdn_stats", "edge", f'"cache_hit_ratio": {hit_ratio}')
        if hit_ratio >= 0.9:
            return Finding(self.name, f"Edge cache healthy (hit ratio {hit_ratio})", "no_fault", self.category,
                           0.1, [ref], None, "Nothing abnormal at the edge.", ctx.iteration)

        if ctx.wants("purges"):                              # deeper check, only when asked
            purge = next((p for p in edge["purges"] if p["scope"] == "/*"), None)
            if purge:
                return Finding(self.name, f"Full purge at {self.hhmm(purge['ts'])} emptied the edge cache; origin overloaded",
                               "cause", self.category, 0.85,
                               [EvidenceRef("cdn_stats", purge["id"], purge["scope"]), ref], purge["ts"],
                               "Purge precedes the hit-ratio drop, which precedes origin saturation.", ctx.iteration,
                               revised_from=ctx.previous.hypothesis if ctx.previous else None)

        return Finding(self.name, f"Edge cache hit ratio dropped to {hit_ratio}", "symptom", self.category,
                       0.5, [ref], edge["dropped_from"], "Explains origin load, not why the cache emptied.", ctx.iteration)
