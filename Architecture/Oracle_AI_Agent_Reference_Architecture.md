# Oracle AI Agent Reference Architecture

## Target Use Case

Secure AI automation for Oracle Fusion Cloud customers across finance, HR, procurement, supply chain, reporting, and document workflows.

## Architecture

```text
User / Business Team
        |
Web App / Chat UI / Teams / Slack
        |
AIOraclePlatformHub
Customer Gateway / Workflow State / Audit / Metrics / Readiness
        |
Policy, Role, and Approval Layer
        |
Agent Orchestrator
        |
+----------------------+----------------------+
|                      |                      |
Oracle Connector      RAG Connector          Workflow Connector
REST APIs / OIC       Policies / SOPs        Approvals / Tickets
|                      |                      |
Oracle Fusion         Vector Database        Business Systems
ERP / HCM / SCM       Postgres pgvector      Email / Jira / ServiceNow
        |
Audit, Monitoring, Evaluation, Security Logs
```

## Local Project Mapping

- AIOraclePlatformHub: hub, routing, workflow state, customer console, readiness, metrics, tools, and MCP registry.
- AIAgentFactory: agent plans, prompt packages, tool registry, marketplace, and runtime checks.
- AISecurityEngine: security supervisor, approvals, risk, audit, and AI/tool governance.
- AIRulesEngineO: deterministic policy evaluation and guardrail decisions.
- AIMemoryEngine: enterprise memory, RAG context, lifecycle, and retrieval.
- AIOICEngine: Oracle Integration Cloud and Fusion Apps execution/dry-run layer.
- AIAIDPEngine: Oracle data platform, RAG, SQL, catalog, Agent Hub, and MCP Gateway.

## Local Model Routing Baseline

All components should use the shared Ollama routes before paid hosted models when the request is internal-only and does not need hosted tools or web/file search:

| Purpose | Local model |
| --- | --- |
| Extraction, code, reasoning, mapping | `phi4:14b` |
| Summarization and synthesis | `llama3.1:latest` |
| Classification and fast routing | `llama3.2:3b` |
| Embeddings and local retrieval | `nomic-embed-text` |

AIOraclePlatformHub owns route selection and audit metadata. AISecurityEngine and AIRulesEngineO own approval and policy checks for hosted fallback. AIMemoryEngine and AIAIDPEngine should use `nomic-embed-text` for local vectorization where policy allows.

## Core Components

- Agent API: FastAPI service exposing task and chat endpoints.
- Oracle connector: customer-approved access through Oracle REST APIs, Oracle Integration Cloud, or extracts.
- RAG connector: document ingestion, chunking, embeddings, retrieval, and citation.
- Policy layer: role-based access, data masking, customer-specific rules.
- Approval workflow: human review before sensitive actions.
- Audit log: prompt, source, tool call, user, timestamp, decision, and outcome.
- Evaluation harness: scenario tests for finance, HR, procurement, and document workflows.

## First Demo Scope

Oracle Finance Agent:

- Ask invoice, purchase order, supplier, or close-status questions.
- Retrieve finance policy and SOP context.
- Query demo Oracle-style finance data.
- Generate answer with source references.
- Draft action for approval.
- Record audit trail.

Recommended implementation path:

1. Run AIOraclePlatformHub locally.
2. Use mock adapters for the first customer-safe demo.
3. Connect AIAgentFactory for agent planning.
4. Connect AIMemoryEngine for policy/SOP context.
5. Add AISecurityEngine and AIRulesEngineO approval/guardrail outputs.
6. Use AIOICEngine dry-run mode for Oracle execution evidence.

## Production Guardrails

- All external requests and responses must pass through AIOraclePlatformHub.
- Internal engines are not customer-facing APIs; they are only called through hub adapters.
- Hub-owned internal governance agents must verify and correct boundary, security, and compliance posture before internal engine routing.
- No direct high-risk transaction execution in early versions.
- Mask sensitive fields unless user role allows access.
- Use customer tenant isolation.
- Store secrets in a managed vault.
- Log tool calls and decisions.
- Add rate limits and fallback responses.
- Keep Oracle as the system of record.
