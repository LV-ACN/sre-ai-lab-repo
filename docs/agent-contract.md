# Agent contract

| Agent | Reads | First pass | Deeper check (when `ctx.wants`) |
|---|---|---|---|
| observability | metrics, traces | Symptom onset (first breach of `error_rate_pct` or `p99_ms` threshold); share of failing-request time per span component -> `attribution` | - |
| application | alert, deploys, app_logs | Release/config change of the alerting service within 30 min before onset -> `cause` (0.55); none -> `symptom` | `traces` / `timeline`: change after onset -> `no_fault`; failing time not in the handler -> `supporting` in the dominant category |
| infrastructure | alert, infra_events | Pressure/eviction warnings; evictions of the service's pods -> `cause` (0.7); pressure only -> `cause` (0.45) | `timeline`: first signal more than 60 s after onset -> `consequence` (0.15) |
| database | db_stats, alert | Pool at max -> `symptom` (0.5); otherwise `no_fault` | `slow_queries` / `schema_changes`: >=10x plan regression near onset; `DROP INDEX` up to 10 min before it -> `cause` (0.85) |

Every agent returns exactly one `Finding` (see `sre_lab/models.py`). Observability runs first; its onset is passed to the others in `AgentContext.onset`.
Agent outputs must be deterministic for the same input (the experiments in the lab rely on it).
