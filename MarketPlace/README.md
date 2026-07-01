# Oracle Fusion AI Agent Marketplace

Status: active workspace  
Primary architecture: `OpenAIFrontierOracleAgentArchitecture`  
Execution boundary: `AIOraclePlatformHub`

## Purpose

This folder is the working home for Oracle Fusion AI agent marketplace packages that are designed with OpenAI front-door architecture and deployed through approved Oracle/Hub execution paths.

Each agent folder should contain the business package, OpenAI runtime plan, schemas, evals, traces, approval gates, and submission evidence needed to move from demo to pilot to marketplace review.

## Marketplace Rules

- Use OpenAI-facing surfaces for reasoning, orchestration, structured outputs, evals, and operator workflow.
- Route live Oracle Fusion, OIC, HCM, ERP, SCM, and CX actions through `AIOraclePlatformHub`.
- Keep demo mode, pilot mode, and production mode visibly separate.
- Use synthetic or approved demo data until a customer data gate is approved.
- Require human approval before HR, finance, customer, security, production, or external-message side effects.
- Preserve auditable evidence: traces, eval results, approval records, security checks, and release notes.

## Current Agent Homes

| Agent ID | Domain | Agent | Status | Primary deliverable |
| --- | --- | --- | --- | --- |
| `HG-HCM-009` | HCM | Performance Review Narrative Agent | OpenAI version created | `HG-HCM-009/OpenAI-HCM-009_Performance_Review_Narrative_Implementation_Plan.docx` |
| `HG-CX-010` | CX | Knowledge Base Author Agent | OpenAI package implemented | `HG-CX-010/OpenAI-CX-010_Oracle_Demo_Preparation_Guide.docx` |

## Standard Agent Folder

```text
<AGENT-ID>/
  README.md
  agent_manifest_openai.yaml
  docs/
  evals/
  schemas/
  traces/
  archive/
```

Use `_templates/` when starting the next Marketplace agent.
