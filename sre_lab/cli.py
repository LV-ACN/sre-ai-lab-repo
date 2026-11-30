"""Command line entry point. Usage: python -m sre_lab.cli <command> ...  (see README)."""
from __future__ import annotations
import argparse, json, os, sys, time
from .evidence import INCIDENTS_DIR, EvidenceStore
from .guard import ActionGuard
from .loop import MAX_ITERATIONS, run_diagnosis
from .memory import LessonMemory, lesson_from
from . import report as rpt

OUT = os.path.join(os.path.dirname(__file__), "..", "out")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="sre_lab")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    d = sub.add_parser("diagnose")
    d.add_argument("incident")
    d.add_argument("--max-iter", type=int, default=MAX_ITERATIONS)
    d.add_argument("--no-memory", action="store_true", help="ignore stored lessons")
    d.add_argument("--decision", choices=["confirm", "reject", "more-info"], help="non-interactive human decision")
    d.add_argument("--reviewer", default=os.environ.get("USER", "on-call"))
    sub.add_parser("lessons")
    sub.add_parser("reset-memory")
    a = p.parse_args(argv)

    if a.cmd == "list":
        for name in sorted(os.listdir(INCIDENTS_DIR)):
            print(name, "-", EvidenceStore(name).get_alert("cli")["title"])
        return 0
    mem = LessonMemory()
    if a.cmd == "lessons":
        print(json.dumps([l.__dict__ for l in mem.load()], indent=2))
        return 0
    if a.cmd == "reset-memory":
        mem.reset(); print("memory cleared"); return 0

    out = os.path.join(OUT, a.incident)
    os.makedirs(out, exist_ok=True)
    guard = ActionGuard(audit_path=os.path.join(out, "audit.jsonl"))
    dx = run_diagnosis(a.incident, memory=LessonMemory(enabled=not a.no_memory), max_iterations=a.max_iter, guard=guard)
    store = EvidenceStore(a.incident, guard=guard)
    r = rpt.build(dx, store)
    print(rpt.to_markdown(r))

    # HUMAN DECISION - the only place a diagnosis becomes a decision, and the only place a lesson is stored.
    decision = a.decision
    if decision is None and sys.stdin.isatty():
        decision = input("Decision [confirm / reject / more-info]: ").strip() or "more-info"
    decision = decision or "more-info"
    r["human_decision"] = {"decision": decision, "reviewer": a.reviewer, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                           "note": "Approval records intent only; changes go through the normal change process."}
    if decision == "confirm" and dx.status == "converged":
        lesson = lesson_from(a.incident, r["root_cause_category"], set(dx.tags), dx.checks_that_resolved, a.reviewer)
        if lesson.pattern and lesson.check:
            mem.add(lesson)
            r["human_decision"]["lesson_stored"] = lesson.lesson_id
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, indent=2)
    with open(os.path.join(out, "report.md"), "w", encoding="utf-8") as f:
        f.write(rpt.to_markdown(r))
    print(f"Decision recorded: {decision}. Report written to out/{a.incident}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
