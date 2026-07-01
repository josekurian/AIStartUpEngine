# AI Agent Optimization And Tuning Library

Status date: 2026-06-22  
Scope: Required optimization and tuning requirements for HybridGenAI workspace agents, AI agents, AI workflows, sub-agents, and AI assistants.

## Operating Requirement

Every optimization cycle must consider whether the project should add, split, upgrade, or retire AI Agents, AI Workflows, required Sub-Agents, and AI assistants.

Do not optimize only the wording of prompts. Optimize the full operating system:

- Agent roles and handoffs.
- Required sub-agents and specialist reviewers.
- Workflow steps, gates, and outputs.
- Tool and connector access.
- Retrieval sources and memory.
- Model routing and fallback policy.
- Quality evaluation and acceptance criteria.
- Cost, speed, reliability, security, and governance.

## Required Tuning Files

| File | Purpose |
| --- | --- |
| `Agent_And_SubAgent_Optimization.md` | Defines when to add more AI Agents, Sub-Agents, and AI assistants. |
| `Workflow_Optimization.md` | Defines how to tune and expand AI Workflows. |
| `Prompt_And_Context_Tuning.md` | Defines prompt, instruction, memory, and context tuning. |
| `Model_Routing_And_Capability_Tuning.md` | Defines model selection, routing, fallback, and capability tuning. |
| `Tool_MCP_And_Assistant_Tuning.md` | Defines tool, MCP, connector, assistant, and automation tuning. |
| `Retrieval_Memory_And_Knowledge_Tuning.md` | Defines knowledge base, file search, vector search, and memory tuning. |
| `Evaluation_And_Quality_Tuning.md` | Defines evals, graders, scorecards, and release gates. |
| `Performance_Cost_And_Reliability_Tuning.md` | Defines speed, token, cost, retry, and uptime tuning. |
| `Security_Governance_And_Approval_Tuning.md` | Defines approval, data, privacy, prompt-injection, and risk tuning. |
| `Optimization_Runbook.md` | Defines the repeatable process for using these files. |

## Required Use

Use this library when:

- A new workflow is created.
- A workflow produces weak, slow, expensive, unsafe, or inconsistent output.
- A new customer use case appears.
- A new tool, connector, MCP server, engine, or assistant is introduced.
- A recurring task still depends too heavily on the founder.
- The project adds a new service line, demo, partner motion, or product module.
- Security, legal, cost, or quality issues appear.

## Optimization Decision Checklist

For every tuning request, answer:

1. Should this be handled by an existing agent, a new agent, a required sub-agent, or an AI assistant?
2. Does the workflow need a new step, review gate, output artifact, or approval record?
3. Does the agent need better context, a better prompt, better tools, or a better model?
4. Does the workflow need evaluation before it is trusted?
5. Does the change affect customer-facing, financial, legal, security, HR, production, or external-send behavior?
6. What human approval is required before activation?

## Default Routing

| Need | Primary file |
| --- | --- |
| Add more agents or sub-agents | `Agent_And_SubAgent_Optimization.md` |
| Add or improve workflows | `Workflow_Optimization.md` |
| Improve answer quality | `Prompt_And_Context_Tuning.md` and `Evaluation_And_Quality_Tuning.md` |
| Improve tool execution | `Tool_MCP_And_Assistant_Tuning.md` |
| Improve research and source use | `Retrieval_Memory_And_Knowledge_Tuning.md` |
| Improve cost or latency | `Performance_Cost_And_Reliability_Tuning.md` |
| Improve data safety or approval gates | `Security_Governance_And_Approval_Tuning.md` |
| Run a complete tuning cycle | `Optimization_Runbook.md` |

