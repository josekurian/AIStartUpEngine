# GPT as Code Operating Model

Status: initial implementation standard  
Source pattern: `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/docs/GPT-as-Code-Playbook.md`

## Purpose

HybridGenAI will manage Custom GPTs, assistants, agent instructions, tools, policies, schemas, runbooks, and evals as versioned implementation artifacts.

This prevents one-off prompt drift and creates a promotion path from draft assistant to demo assistant to pilot-ready assistant.

## What GPT as Code Means Here

| Category | Artifact | Rule |
| --- | --- | --- |
| Instructions as code | `assistants/*.md`, `agents/*.md` | Every assistant and agent has versioned mission, rules, tools, approvals, and output format. |
| Tools as contracts | `schemas/openapi/*.yaml`, `schemas/mcp/*.md` | Tools are constrained by schemas, auth, tenant scope, risk classification, and approval requirements. |
| Policies as code | `guardrails/*.md` | Data, approval, environment, secrets, redaction, and tool policies are explicit. |
| Runbooks as code | future `runbooks/*.md` | Every executable workflow has prechecks, steps, rollback, post-checks, and evidence. |
| Evals as code | `evals/*.md`, future cases | Prompt injection, policy bypass, tool misuse, retrieval quality, and evidence completeness are tested before promotion. |
| Traces as evidence | `traces/*.md` | Tool calls, approvals, model routing, and eval results are observable. |

## Promotion Path

| Stage | Allowed behavior | Required artifacts |
| --- | --- | --- |
| Draft | Internal design only | instructions, risks, owner |
| Prototype | Synthetic/demo data only | tool schema draft, eval checklist, guardrails |
| Demo | Customer-safe demo | synthetic data, acceptance checks, approval gates |
| Pilot | Customer-specific controlled use | SOW, data policy, security review, eval pass, audit |
| Production | Approved operational workflow | runbook, rollback, monitoring, human approvals, evidence retention |

## Broker-Only Execution

Assistants and agents must not call Oracle, OCI, Fusion, customer systems, or production infrastructure directly.

Approved execution path:

```text
Assistant / Agent
        |
OpenAPI Action / MCP Tool
        |
AIOraclePlatformHub
        |
Security + Rules + Approval + Audit
        |
Approved downstream engine or workflow
```

## Required Assistant File Sections

Every assistant instruction file must include:

- name,
- purpose,
- audience,
- allowed data,
- forbidden data,
- allowed tools,
- approval requirements,
- output format,
- refusal/escalation rules,
- eval prompts,
- promotion status.

## Required Tool Contract Fields

Every action/tool schema must identify:

- operation name,
- purpose,
- owner,
- tenant/customer scope,
- auth requirement,
- data classification,
- read/write classification,
- approval requirement,
- audit event fields,
- retry safety,
- rollback requirement where applicable,
- error behavior.

## CI / Review Expectations

Before promotion beyond prototype, reviewers should confirm:

- no secrets in prompts,
- no broad execution tools,
- no direct production write path,
- approvals before writes,
- evidence references for decisions,
- synthetic or approved data only,
- eval cases exist,
- trace requirements are documented.

