# Judge, loop and learning specification

## Judge (`sre_lab/judge.py`)
| Rule | Value |
|---|---|
| Evidence validity | verified refs / cited refs (`store.verify`) |
| Candidate | only findings with `kind == "cause"` |
| Score | confidence x validity; x0.30 if first_signal > onset + 60 s; +0.10 per corroborating agent (same category; kinds cause/symptom/supporting/attribution; max +0.20); cap 0.99; 0 if validity is 0 |
| Conflict | two candidates, different categories, both confidence >= 0.40 |
| Conflict status | `open` if both scores >= 0.40; else `resolved_by_timeline` (one is after onset) or `resolved_by_evidence` |
| Converge | top >= 0.75 AND top - runner-up >= 0.20 AND no open conflict |
| Re-evaluation | symptom -> ask its agent "what caused it?" (database focus: slow_queries, schema_changes); after-onset cause -> focus timeline; cause disagreeing with the observability attribution -> focus traces |
| Safety | scan logs for instruction-like text; report as warning; never act |

## Loop (`sre_lab/loop.py`)
- `MAX_ITERATIONS = 3`, hard bound (a caller may lower it, never raise it).
- Iteration: Observability first -> specialists with onset, peers, own previous finding, judge request and lesson hints -> judge.
- Only agents the judge asked are re-run; others carry their finding forward.
- Not converged after the bound -> `escalated_low_confidence`.
- On convergence, record `checks_that_resolved` = focus areas the judge asked for + lesson hints used.

## Learning (`sre_lab/memory.py`)
- Symptom tags: `error_spike`, `db_pool_saturated`, `recent_migration` (migration in the 30 min before onset), `recent_deploy` (+-30 min), `node_pressure`, `pod_evictions`.
- A lesson = tags relevant to the confirmed category + `checks_that_resolved`. Stored ONLY when a human confirms a converged diagnosis.
- Matching lessons (pattern subset of current tags) become `ctx.hints`. Hints change where agents look first, never the score.

## Report (`sre_lab/report.py`)
Probable root cause, verified supporting evidence, conflicts (with status), confidence (High >= 0.8, Medium >= 0.6, Low), iteration history, read-only verification steps, proposed actions (all `requires_human_approval`), human decision.
