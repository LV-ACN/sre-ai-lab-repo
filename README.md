# sre-ai-lab-repo: Breezewood Hotels SRE multi-agent diagnosis lab

Read-only Application, Infrastructure, Database and Observability agents, a Judge/Orchestrator, and a bounded
adaptive learning loop that diagnoses synthetic incidents and hands the decision to a human.

**Stack:** Python 3.11+ standard library only (no `pip install`), Cursor Agent, a local read-only MCP server.

## Layout
| Path | Purpose | Status |
|---|---|---|
| `incidents/INC-4821` | reservations-api 5xx/latency (core lab) | data, do not modify |
| `incidents/INC-4822` | loyalty-api 5xx (extended E1) | data, do not modify |
| `incidents/INC-4833` | availability-api latency (extended E2) | data, do not modify |
| `sre_lab/models.py`, `evidence.py`, `guard.py` | contracts, read-only evidence store, guard + audit | platform, do not modify |
| `mcp/evidence_server.py` | read-only MCP server over the incident bundles | platform, do not modify |
| `sre_lab/agents/*.py` | four specialist agents | **you build** |
| `sre_lab/judge.py`, `loop.py`, `memory.py`, `report.py` | judge, adaptive loop, lesson memory, report | **you build** |
| `sre_lab/cli.py` | command line, human-decision gate | provided |
| `docs/` | use case, agent contract, judge spec | read |
| `reference/sample_agent.py` | style reference for the agent Skill | read |
| `tests/test_platform.py` | guard and evidence tests | provided |

## Commands
```bash
python --version                                   # 3.11 or later
python -m unittest discover -s tests -t .          # run tests
python -m sre_lab.cli list                         # list incidents
python -m sre_lab.cli diagnose INC-4821            # run the loop, then decide confirm / reject / more-info
python -m sre_lab.cli diagnose INC-4821 --decision more-info --max-iter 1
python -m sre_lab.cli diagnose INC-4833 --no-memory
python -m sre_lab.cli lessons                      # human-confirmed lessons
python -m sre_lab.cli reset-memory
```
Reports and the audit log are written to `out/<incident>/` (`report.md`, `report.json`, `audit.jsonl`).

## MCP
`.cursor/mcp.json` registers `incident-evidence` (stdio, `python mcp/evidence_server.py`). Tools are read-only:
`list_incidents, get_alert, get_deploys, get_logs, get_metrics, get_infra_events, get_db_stats, get_traces`.
Calls to anything else are refused and audited in `out/mcp-audit.jsonl`.

Breezewood Hotels is a synthetic training environment. No real systems are contacted.
