# Model Routing Policy

Status: P1 draft  
Source patterns:

- `/Users/josekurian/EnterpriseAIAutomation/orchestrator/policy/model-routing.yaml`
- `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`
- `Operations/SharedServices/AI_Automation_Environment_And_Shared_Services.md`

## Purpose

Define how HybridGenAI should choose model/provider routes for architecture work, demos, evals, internal drafting, and customer-facing workflows.

This policy is advisory until implemented in `AIOraclePlatformHub`, `AISecurityEngine`, and `AIRulesEngineO`.

## Routing Principles

- Route by task risk, quality need, latency need, cost, data sensitivity, tool requirements, and customer-facing status.
- Use local-first routing for eligible internal preparation when quality is sufficient.
- Use hosted OpenAI models when the workflow requires hosted tools, larger context, frontier reasoning quality, customer-facing polish, or evaluated quality improvement.
- Never silently fall back from local to paid/hosted routes. Record the reason.
- Do not use background execution for strict Zero Data Retention or sensitive customer workflows unless retention has been explicitly approved.

## Route Profiles

| Profile | Intended use | Default model/provider posture | Approval |
| --- | --- | --- | --- |
| `local_fast` | classification, routing, light extraction, internal summaries | local small model where available | no special approval if data is internal/non-sensitive |
| `local_reasoning` | internal code, mapping, migration reasoning, draft analysis | local reasoning model where quality is sufficient | no special approval if data is internal/non-sensitive |
| `frontier_balanced` | architecture, agent specs, customer-safe drafts, medium-risk analysis | hosted frontier model with medium reasoning | approval required for customer data |
| `frontier_quality` | high-risk architecture, security, eval design, complex customer-facing artifacts | hosted frontier model with high reasoning | approval required for customer data or external use |
| `hosted_tools` | web search, file search, code interpreter, MCP, image/computer tools | hosted model/tool route | approval depends on data/tool risk |
| `batch_deferred` | non-urgent optimization, eval sweeps, large document analysis | batch/flex-capable route where available | approval if customer data or high-risk artifacts |

## Task Mapping

| Task | Preferred profile | Notes |
| --- | --- | --- |
| internal task classification | `local_fast` | use structured labels |
| source extraction and summarization | `local_reasoning` or `frontier_balanced` | use hosted if source quality matters externally |
| OpenAI/Oracle architecture decisions | `frontier_quality` | cite current docs when external claims matter |
| Custom GPT instruction drafting | `frontier_balanced` | security review before use |
| schema generation | `frontier_balanced` | validate schemas separately |
| eval design | `frontier_quality` | include negative tests |
| demo script drafting | `frontier_balanced` | human approval before customer use |
| customer-facing proposal/SOW/security response | `frontier_quality` | human approval required |
| live workflow execution | backend route only | model selection must be logged and approved by policy |

## Risk Tier Mapping

| Risk tier | Default profile | Requirement |
| --- | --- | --- |
| Low | `local_fast` or `local_reasoning` | audit route only |
| Medium | `frontier_balanced` or approved local route | record route reason |
| High | `frontier_quality` | human approval for customer data/external output |
| Critical | `frontier_quality` plus policy review | explicit security/governance approval |

## Required Route Metadata

Every routed model call should record:

- workflow ID,
- agent/assistant name,
- task type,
- provider,
- model,
- reasoning effort,
- hosted tools enabled,
- prompt cache key if used,
- data classification,
- customer/tenant scope if applicable,
- fallback reason if fallback occurred,
- approval ID if required,
- trace ID.

## Fallback Rules

- If local quality fails, create an escalation note with the failed task, failure mode, and proposed hosted route.
- If hosted route is unavailable, return a structured degraded-mode response.
- If data classification is unclear, do not route to hosted tools; request classification.
- If a workflow requires web/file/MCP hosted tools, route through the approved hosted tools profile and log the tool-data boundary.

## Promotion Requirement

Before an agent workflow is customer-facing, compare model routes on:

- answer quality,
- groundedness,
- schema validity,
- latency,
- cost,
- approval correctness,
- prompt-injection resistance.

