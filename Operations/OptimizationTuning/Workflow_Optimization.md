# Workflow Optimization

Status date: 2026-06-22

## Requirement

Every new or tuned workflow must evaluate whether it needs additional AI Agents, required Sub-Agents, AI assistants, approval gates, and evaluation steps.

## Workflow Types

| Workflow type | Optimization focus |
| --- | --- |
| Research workflow | Source quality, freshness, claim separation, citation discipline. |
| Sales workflow | Personalization, approval readiness, CRM hygiene, follow-up timing. |
| Delivery workflow | Scope clarity, assumptions, acceptance criteria, customer handoff. |
| Product workflow | Signal quality, prioritization, roadmap evidence, release readiness. |
| Governance workflow | Risk classification, approval traceability, policy consistency. |
| Operations workflow | Owner clarity, cadence, blocker removal, executive decisions. |
| Tool workflow | Tool safety, dry-run behavior, retry limits, audit logs. |
| Monitoring workflow | Thresholds, alert quality, escalation, false-positive reduction. |

## Required Workflow Review

For each workflow, tune:

1. Trigger: What starts the workflow?
2. Inputs: What source documents, systems, and data are required?
3. Agents: Which primary agent owns it?
4. Sub-agents: Which specialist reviewers are mandatory?
5. Steps: Which steps can be automated, drafted, or only recommended?
6. Tools: Which tools are read-only, write-capable, or blocked?
7. Outputs: Which artifacts must be created or updated?
8. Approval: Which human gate applies?
9. Evaluation: What scorecard determines quality?
10. Metrics: How will speed, quality, cost, and impact be measured?

## Expansion Rules

Add a workflow when:

- The same multi-step task recurs.
- Handoffs between agents are unclear.
- A customer-facing artifact needs consistent review.
- A new service line or product module needs repeatable execution.
- A new tool or connector creates a new operational path.

Split a workflow when:

- One workflow has multiple approval classes.
- A workflow mixes internal planning with external commitments.
- One part can be automated safely and another part requires human approval.
- Different agents need different tool permissions.

## Required Workflow Output

Each tuned workflow should update or create:

- Human-readable runbook section in `Operations/Workflows/Startup_AI_Workflows.md`.
- Machine-readable entry in `Operations/Workflows/AI_Workflow_Catalog.yaml`, when automation is planned.
- Approval record in `Operations/Approvals/Queue/` for external or high-risk actions.
- Agent output using `Operations/Templates/Agent_Output_Template.md`.

