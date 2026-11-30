# SRE role-based use case (from the Marriott role use-case workbook)

- Build read-only Application, Infrastructure, Database, and Observability agents.
- Implement a Judge/Orchestrator that correlates findings, validates evidence, and identifies conflicts across agents.
- Implement an Adaptive Multi-Agent Learning Loop that enables agents to update and refine their diagnosis based on feedback, new evidence, and findings from other agents.
- The adaptive loop should allow agents to learn from previous diagnostic iterations, improving subsequent reasoning and recommendations for similar scenarios.
- When findings conflict or confidence is low, the Judge should loop the problem back to the relevant agents for re-evaluation.
- Keep the adaptive loop bounded and controlled, with defined iteration limits and human oversight.
- Produce a consolidated output containing probable root cause, supporting evidence, conflicts, confidence level, and recommended next steps.
- Agents must remain read-only. No autonomous remediation, configuration change, restart, deployment, or database update is permitted without human approval.

Key training concept:
Observe -> Diagnose -> Collaborate -> Judge -> Adaptive Loop -> Update/Learn -> Re-evaluate -> Final Diagnosis -> Human Decision
