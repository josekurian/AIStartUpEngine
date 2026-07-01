# OpenAIFrontierOracleAgentArchitecture

Status: implementation started  
Started: June 25, 2026  
Parent plan: `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`

## Mission

Define and operate the OpenAI-facing architecture layer for HybridGenAI's Oracle enterprise AI agent portfolio.

This project owns the front-door architecture, agent assignment model, action schemas, MCP patterns, assistant instructions, eval standards, traces, guardrails, and implementation task routing. It does not replace the existing Oracle AI platform projects.

## Architecture Boundary

All production or high-risk execution must route through `AIOraclePlatformHub`.

```text
Custom GPTs / ChatGPT Apps / Workspace Agents
        |
GPT Actions / MCP / OpenAPI Schemas
        |
AIOraclePlatformHub
        |
AIAgentFactory + AISecurityEngine + AIRulesEngineO
        |
AIMemoryEngine + AIOICEngine + AIAIDPEngine
        |
AIFusionMigrationEngine / Finance / Healthcare / RAG packages
```

## Project Rules

- Keep current projects as the implementation backbone.
- Use this project for architecture, prompts, schemas, guardrails, schedules, evals, and assignment documents.
- Do not store customer secrets here.
- Do not bypass `AIOraclePlatformHub`.
- Do not enable direct live customer transaction execution from Custom GPTs or assistants.
- Use synthetic or approved demo data only.
- Require human approval before external customer communications, pricing, legal/security responses, production changes, or customer-data handling.

## Initial Workstreams

| Workstream | First artifact |
| --- | --- |
| Source architecture review | `docs/Frontier_Architecture_Source_Review.md` |
| GPT as Code operating model | `docs/GPT_as_Code_Operating_Model.md` |
| Architecture standards | `docs/OpenAI_Architecture_Standards.md` |
| Workspace and agent assignment | `docs/Workspace_Agent_Assignment_Model.md` |
| Implementation task queue | `tasks/Implementation_Task_Queue.md` |
| First three demos | `docs/First_Three_Demo_Implementation_Backlog.md` |
| Evals | `evals/Initial_Eval_Plan.md` |
| Guardrails | `guardrails/OpenAI_Tool_And_Agent_Guardrails.md` |
| Schedules | `schedules/Agent_Implementation_Schedule.md` |
| OpenAPI schema inventory | `schemas/openapi/README.md` |
| MCP schema inventory | `schemas/mcp/README.md` |
| Assistant strategy | `assistants/Custom_GPT_Assistant_Strategy.md` |
| Approval matrix | `guardrails/Approval_Matrix.md` |
| Model routing policy | `guardrails/Model_Routing_Policy.md` |
| Workflow spec standard | `schemas/Workflow_Spec_Standard.md` |

## Start Gates

Implementation can proceed only inside the following boundaries:

1. Architecture, security, and data gates are documented.
2. Demo and production modes remain separated.
3. Agents have owners, inputs, outputs, tools, gates, and acceptance criteria.
4. Evals exist before agent behavior is promoted beyond prototype.
5. Human approval is required for high-risk actions.
