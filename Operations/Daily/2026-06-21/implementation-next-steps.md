# Implementation Next Steps

Date: 2026-06-21

## Recommended Build Sequence

| Step | Build item | Why it matters | Owner | Status |
| --- | --- | --- | --- | --- |
| 1 | Daily dated folder convention | Creates an auditable daily operating rhythm. | Knowledge Steward Agent | Complete |
| 2 | Daily task list template | Gives the Chief of Staff Agent a repeatable artifact. | Chief of Staff Agent | Complete |
| 3 | Approval queue convention | Prevents uncontrolled external actions. | Security and Governance Agent | Existing, needs daily linkage |
| 4 | Agent runtime wrapper | Runs workspace agents through one controlled orchestrator. | Demo and Solution Architect Agent | Not started |
| 5 | OpenAI Responses API adapter | Handles model calls, tools, structured outputs, and state. | Demo and Solution Architect Agent | Not started |
| 6 | Agents SDK orchestration layer | Adds specialist agents, handoffs, guardrails, tracing, and human review. | Product Roadmap Agent | Not started |
| 7 | Connectors/MCP plan | Connects calendar, email, files, Teams, GitHub, CRM, and internal systems through approved tools. | Security and Governance Agent | Not started |
| 8 | Evaluation suite | Measures output quality before broad automation. | Product Roadmap Agent | Not started |
| 9 | Daily automation schedule | Creates morning plan, midday review, and end-of-day summary. | Chief of Staff Agent | Not started |
| 10 | Root environment template | Centralizes model, connector, hub, engine, approval, and compliance settings. | Security and Governance Agent | Complete |
| 11 | Shared services optimization policy | Allows agents to optimize prompts/tools/evals while preserving human approval and safety gates. | Product Roadmap Agent | Complete |

## Minimal Working Operating Loop

1. Each morning, create `Operations/Daily/YYYY-MM-DD/`.
2. Chief of Staff Agent reads open tasks, backlog, approvals, calendar/email summaries if connected, and yesterday's end-of-day summary.
3. Agent writes `daily-task-list.md`.
4. Specialist agents draft outputs into the same dated folder or their domain folders.
5. Any external or high-risk action creates an approval record in `Operations/Approvals/Queue/`.
6. Human reviews only approval records and high-priority decisions.
7. End-of-day workflow writes a progress summary, open blockers, and next-day carryover.

## First Engineering Tasks

| Task | Target file/module | Acceptance criteria |
| --- | --- | --- |
| Create daily folder generator | New script or workflow command | Given a date, creates daily folder and standard files. |
| Create daily task schema | YAML or JSON schema | Tasks include owner, agent, approval class, status, due date, artifact link. |
| Create approval sync | Queue index update | Daily folder references all approvals opened that day. |
| Add AIOraclePlatformHub route | `/v1/startup/daily-plan` or equivalent | Request enters hub, routes to workspace-agent workflow, stores audit event. |
| Add model adapter | Local Ollama first, OpenAI Responses API for approved hosted capabilities | Use `phi4:14b` for reasoning/extraction/code, `llama3.1:latest` for summaries, `llama3.2:3b` for classification/routing, and `nomic-embed-text` for embeddings. |
| Add trace/eval hooks | Agent runtime | Every daily run can be inspected and scored. |
| Add env loader and validator | Startup runtime | Reads `.env`, validates required keys by enabled service, and refuses unsafe live modes without approval. |
| Add capability sync job | AIOraclePlatformHub | Reads backend engine readiness/tool catalogs and updates shared service capability records. |
