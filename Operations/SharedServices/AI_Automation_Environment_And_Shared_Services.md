# AI Automation Environment And Shared Services

Status date: 2026-06-21

## Purpose

This file defines how Workspace Agents, AI Agents, AI Workflows, AIOraclePlatformHub, and backend engines should use shared environment configuration.

Secrets must live in a local `.env`, deployment secret manager, or platform-specific vault. The root `.env.example` is a placeholder template only.

## Configuration Principles

- Keep all model names, provider URLs, connector IDs, and feature flags centralized.
- Never commit real API keys, OAuth tokens, passwords, private keys, or customer credentials.
- Default to dry-run mode for all external, write-like, financial, customer, production, hiring, or publishing actions.
- Route customer-facing or tool-executing requests through AIOraclePlatformHub.
- Require human approval for external sends and sensitive MCP/tool calls.
- Prefer official OpenAI-hosted tools, official connectors, or self-operated MCP servers.
- Prefer local Ollama models for eligible internal extraction, summarization, classification, routing, embeddings, code, and reasoning work to reduce token expense.
- Use OpenRouter only as an explicit fallback or routing option, not as an invisible replacement for OpenAI.

## Shared Service Groups

| Group | Environment variables | Used by |
| --- | --- | --- |
| Local Ollama models | `OLLAMA_*`, `MODEL_ROUTER_*` | Internal extraction, summarization, classification, routing, embeddings, code, and reasoning workloads |
| OpenAI platform | `OPENAI_*` | Workspace Agents, AIOraclePlatformHub, AIAgentFactory, AIMemoryEngine, AIAIDPEngine |
| OpenRouter fallback | `OPENROUTER_*`, `MODEL_ROUTER_*` | Model routing layer and experiments |
| Hub and engines | `AIORACLEPLATFORMHUB_*`, `AIAGENTFACTORY_*`, `AISECURITYENGINE_*`, `AIRULESENGINEO_*`, `AIMEMORYENGINE_*`, `AIOICENGINE_*`, `AIAIDPENGINE_*` | AIOraclePlatformHub and companion engines |
| Google Workspace | `GOOGLE_*`, `OPENAI_CONNECTOR_GOOGLE_*` | Daily planning, email triage, calendar planning, Drive document retrieval |
| Microsoft 365 | `MICROSOFT_*`, `OPENAI_CONNECTOR_MICROSOFT_*`, `OPENAI_CONNECTOR_OUTLOOK_*`, `OPENAI_CONNECTOR_SHAREPOINT` | Teams digest, Outlook email/calendar, SharePoint retrieval |
| LinkedIn | `LINKEDIN_*` | Content and Thought Leadership Agent |
| GitHub | `GITHUB_*` | Product Roadmap Agent, Demo and Solution Architect Agent |
| CRM and email | `CRM_*`, `HUBSPOT_*`, `SALESFORCE_*`, `SMTP_*` | Sales Development Agent, Email Drafting and Approval Agent |
| Oracle | `ORACLE_*` | Oracle Finance/HR/Procurement agents and AIOICEngine |
| Storage/vector/cache | `DATABASE_URL`, `POSTGRES_DSN`, `REDIS_URL`, `VECTOR_DB_*`, `PGVECTOR_*`, `QDRANT_*`, `PINECONE_*` | Memory, retrieval, audit, task state |
| MCP/shared services | `MCP_*`, `INTERNAL_STARTUP_MCP_*` | Tool registry, connectors, private internal tools |
| Compliance | `ZERO_DATA_RETENTION_REQUIRED`, `DATA_RESIDENCY_REGION`, `CUSTOMER_DATA_ALLOWED_IN_MODEL_PROMPTS`, `PII_DETECTION_ENABLED`, `PHI_DETECTION_ENABLED` | Security and Governance Agent, AISecurityEngine |

## Local Ollama Baseline

All shared engines and backend services must read these routes from environment variables instead of hard-coding paid model names.

| Route | Local model | Installed size | Primary use |
| --- | --- | --- | --- |
| Reasoning, extraction, and code | `phi4:14b` | 9.1 GB | Structured extraction, code assistance, migration mapping, internal reasoning, and non-customer-confidential analysis. |
| Summarization | `llama3.1:latest` | 4.9 GB | Daily recaps, document summaries, meeting notes, run summaries, and internal synthesis. |
| Classification and fast routing | `llama3.2:3b` | 2.0 GB | Intent routing, tagging, triage, scoring, deduplication, and cheap first-pass decisions. |
| Embeddings | `nomic-embed-text` | 274 MB | Local vectorization, retrieval indexes, memory search, and RAG preparation. |

Total local model footprint is approximately 16.3 GB. The local endpoint is `http://localhost:11434`, and the provider priority is `local,openai,openrouter` unless an approved workflow requires a hosted capability.

## Required Local Model Rules

- Use Ollama first for internal-only tasks that do not require hosted tools, live web search, managed file search, large external context, or customer-facing quality guarantees.
- Use `phi4:14b` for extraction, code, reasoning, mapping, migration analysis, and backend planning tasks.
- Use `llama3.1:latest` for summaries, recaps, synthesis, and report condensation.
- Use `llama3.2:3b` for classification, routing, labels, guardrail pre-checks, scoring, and cheap first-pass triage.
- Use `nomic-embed-text` for local embeddings before using a paid embedding model.
- Keep OpenAI available for approved customer-facing outputs, hosted tools, deep research, web/file search, tool-heavy agent runs, and workflows where evals show local quality is not sufficient.
- Do not send customer confidential data to a new hosted provider or fallback route without approval.
- Log the selected route, selected model, reason for selection, and fallback reason in backend audit or run metadata.
- If a local model fails or quality is insufficient, stop or request approved fallback instead of silently switching to a paid provider.

## Agent Optimization Policy

Agents may optimize prompts, tool descriptions, workflow routing, and evaluation criteria. They may not silently change approval policy, model provider, data-retention mode, production write access, or external-send behavior.

All optimization and tuning work must use `Operations/OptimizationTuning/Optimization_Runbook.md`. Each optimization cycle must evaluate whether to add more AI Agents, AI Workflows, required Sub-Agents, or AI assistants before changing prompts, tools, retrieval, model routing, or automation behavior.

| Optimization area | Agent can do | Human approval required |
| --- | --- | --- |
| Prompt wording | Draft improved instructions and output formats. | Before replacing production prompts. |
| Tool descriptions | Propose clearer descriptions, side effects, retry safety, and error modes. | Before exposing tools to agents. |
| Model routing | Recommend model/provider changes based on evals. | Before enabling fallback or switching provider. |
| Evals | Add test cases and graders for daily plans, emails, research, security, proposals. | Before using eval results to auto-promote changes. |
| Connectors/MCP | Recommend allowed tools and approval modes. | Before connecting private data or write-capable tools. |
| Engine capability sync | Read engine readiness/catalog endpoints and propose updates. | Before enabling new engine actions. |
| Agent and workflow expansion | Propose new AI Agents, Sub-Agents, AI assistants, and AI Workflows when recurring work or risk requires them. | Before activation, tool access, or customer-facing use. |

## Latest AI Capability Enablement

The shared services should support these capability flags:

| Capability | Env flag | Default | Notes |
| --- | --- | --- | --- |
| Agent tracing | `OPENAI_AGENTS_TRACING_ENABLED` | true | Use traces for debugging and later evals. |
| Evals | `OPENAI_EVALS_ENABLED` | true | Score key agent outputs before broad automation. |
| Tool search | Model/tool config | enabled when supported | Use for large tool catalogs to reduce context and cost. |
| Deep research | `OPENAI_DEEP_RESEARCH_MODEL` | `o3-deep-research` | Use for market, account, legal, and technical research. |
| Background mode | `OPENAI_BACKGROUND_MODE_ENABLED` | false | Enable for long-running research when retention policy allows it. |
| File search | `OPENAI_FILE_SEARCH_ENABLED` | true | Use for workspace knowledge and source-backed answers. |
| Web search | `OPENAI_WEB_SEARCH_ENABLED` | true | Use for public research, with source review. |
| Local model routing | `OLLAMA_ENABLED` | true | Use Ollama first for local internal tasks; paid providers remain explicit fallback paths. |
| MCP approvals | `MCP_APPROVAL_DEFAULT` | always | Keep sensitive tool calls visible and approved. |
| Prompt injection monitor | `PROMPT_INJECTION_MONITOR_ENABLED` | true | Required when using web, file, or MCP content. |

## Engine Optimization Responsibilities

| Engine | Optimization responsibility |
| --- | --- |
| AIOraclePlatformHub | Sync engine catalogs, enforce approval policy, route requests, log audit events, expose readiness/metrics/tools, and make local Ollama the default route for eligible internal workloads. |
| AIAgentFactory | Compile agent definitions, prompts, tool contracts, eval fixtures, release packages, and local model routing hints for each agent. |
| AISecurityEngine | Review connector risk, data sharing, approval gates, PII/PHI controls, security evidence, and whether a request is allowed to use local or hosted models. |
| AIRulesEngineO | Maintain deterministic policy rules for approval classes, allowed actions, blocked actions, and model-route decisions. |
| AIMemoryEngine | Index approved workspace docs, retain task memory, compress context, enforce retention, and prefer `nomic-embed-text` for local embeddings. |
| AIOICEngine | Keep Oracle actions in dry-run until customer-approved credentials and approvals exist, and use local models for internal mapping, validation, and run summaries. |
| AIAIDPEngine | Provide catalog, RAG, SQL, MCP Gateway, and data workflow capabilities under hub control, using local embeddings and local summarization where approved. |

## Required Daily Checks

Each daily operations run should check:

1. `.env` exists locally or deployment secrets are configured.
2. `EXECUTION_MODE` is not accidentally set to `LIVE`.
3. `HUMAN_APPROVAL_REQUIRED=true`.
4. `ALLOW_EXTERNAL_SEND=false` unless an approved sending workflow is active.
5. Hub and engine health checks pass.
6. Connector scopes are read-only unless a reviewed write workflow exists.
7. Approval queue has records for any external or high-risk work.
