# Agent Implementation Schedule

Status: active  
Started: June 25, 2026

## Immediate Agent Starts

The first implementation work has started with parallel delegated agents:

| Agent | Frequency | First focus |
| --- | --- | --- |
| OpenAI Architecture Agent | immediate, then daily review | OpenAI standards, GPT Actions, MCP, guardrails |
| Agent Assignment Model worker | immediate, then daily review | Workspace Agent, AI Agent, Sub-Agent, and Assistant task ownership |
| Demo Package worker | immediate, then daily review | Finance, Healthcare Prior Authorization, and Enterprise RAG demo backlogs |

## Recurring Schedule Recommendation

| Automation | Cadence | Purpose |
| --- | --- | --- |
| Architecture and Guardrails Review | Daily, weekday morning | Review architecture standards, guardrails, and schema work against current task queue. |
| Demo Implementation Standup | Daily, weekday morning | Review first three demo backlog, blockers, acceptance criteria, and next tasks. |
| Sales and Delivery Packaging Review | Weekly | Convert approved demo work into briefs, discovery forms, and delivery runbooks. |
| Security and Approval Review | Weekly | Review pending approval gates, high-risk actions, security evidence, and external claims. |

## Active Codex Automations

| Automation ID | Schedule | Scope |
| --- | --- | --- |
| `openai-frontier-architecture-review` | Daily at 8:00 AM | Architecture standards, guardrails, schema inventory, current blockers, and next tasks. |
| `oracle-agent-demo-implementation-standup` | Daily at 8:30 AM | Finance, Healthcare Prior Authorization, and Enterprise Knowledge/RAG demo progress. |
| `hybridgenai-sales-delivery-packaging-review` | Mondays at 10:00 AM | Sales briefs, discovery forms, SOW assumptions, ROI inputs, and delivery runbooks. |
| `hybridgenai-security-approval-review` | Fridays at 9:00 AM | Approval gates, high-risk actions, data-handling risk, and external-claim risk. |

## Human Approval Gates

The schedules may run automatically, but these decisions remain manual:

- Start or stop a customer-facing project.
- Share customer-facing artifacts externally.
- Approve pricing, legal, security, or production commitments.
- Connect to live customer systems.
- Use customer data in a model workflow.
