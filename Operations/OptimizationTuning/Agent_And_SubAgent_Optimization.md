# Agent And Sub-Agent Optimization

Status date: 2026-06-22

## Requirement

Every project improvement must evaluate whether more AI Agents, required Sub-Agents, or AI assistants are needed.

Add a new agent when work has a recurring mission, distinct inputs, repeatable outputs, separate approval needs, or a different risk profile from existing agents. Add a sub-agent when a specialist review is required inside a larger workflow but does not need to own the workflow end to end.

## Agent Types To Consider

| Type | Use When | Example |
| --- | --- | --- |
| Executive agent | Work requires prioritization, synthesis, routing, or decision preparation. | Chief of Staff Agent |
| Research agent | Work requires source-backed investigation. | Web Research Agent |
| Domain agent | Work requires specialized business context. | Oracle Finance Automation Agent |
| Delivery agent | Work turns customer needs into plans, demos, or implementation artifacts. | Solution Delivery Agent |
| Governance agent | Work creates security, legal, privacy, financial, or compliance risk. | Security and Governance Agent |
| QA agent | Work needs independent review before acceptance. | Evaluation and QA Agent |
| Knowledge agent | Work depends on indexing, deduping, tagging, or source-of-truth management. | Knowledge Steward Agent |
| Assistant | Work is narrow, user-facing, or embedded inside a tool or workflow. | Proposal Formatting Assistant |

## Required Sub-Agents

Use these sub-agents whenever the parent workflow touches the listed risk or quality area.

| Sub-Agent | Required For |
| --- | --- |
| Claims Review Sub-Agent | Public copy, sales decks, proposals, partner submissions, research-backed claims. |
| Security Review Sub-Agent | Customer data, integrations, MCP tools, connectors, architecture, questionnaires. |
| Legal Intake Sub-Agent | NDA, MSA, SOW, DPA, privacy, employment, vendor, or partner terms. |
| Finance Review Sub-Agent | Pricing, ROI, budget, spend, runway, margin, invoice, or vendor cost. |
| Tool Safety Sub-Agent | Write-capable tools, external sends, production actions, credentialed systems. |
| Evaluation Sub-Agent | New prompts, workflows, models, agents, or assistant releases. |
| Knowledge Steward Sub-Agent | New source documents, retrieval changes, memory updates, or artifact organization. |

## Add-Agent Trigger Rules

Create or propose a new agent when any of these are true:

- The same task appears three or more times in a month.
- A workflow requires expertise not owned by the current primary agent.
- A human repeatedly rewrites the same type of output.
- A task has a separate approval class from its parent workflow.
- The work needs its own metrics, backlog, source set, or runbook.
- The work has tool access that should not be shared with the parent agent.
- The project enters a new domain, such as healthcare, finance, HR, procurement, document AI, partner operations, investor relations, or managed operations.

## Agent Definition Template

Use this structure for every new agent:

```text
Agent name:
Mission:
Primary workflows:
Required sub-agents:
Inputs:
Allowed tools:
Blocked tools/actions:
Outputs:
Approval class:
Human gate:
Success metrics:
Failure modes:
Owner:
Activation date:
```

## Acceptance Criteria

An added agent is ready only when:

- It has a clear mission and boundary.
- It has named required sub-agents where risk exists.
- It uses `Operations/Templates/Agent_Output_Template.md`.
- It has an approval class and human gate.
- It has at least one quality metric.
- Its tools and data sources are explicitly allowed.
- It is linked from the operating model or workflow catalog.

