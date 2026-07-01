# HybridGenAI MCP Plan

Status: P3 local read-only resource adapter and transport security design ready  
Source pattern: `/Users/josekurian/EnterpriseAIAutomation/mcp-server/index.js`

## Purpose

Define the first MCP resources and tools for ChatGPT Apps, private knowledge, and API integrations while preserving `AIOraclePlatformHub` as the execution boundary.

## Initial MCP Server Scope

Server label: `hybridgenai_frontier`

Primary use cases:

- expose approved source documents as read-only resources,
- expose agent catalog/readiness and universal agent metadata as read-only resources/tools,
- expose Select AI agent metadata and preview contracts as read-only resources,
- expose HDL/FBDI load-factory template metadata and validation gates as read-only resources,
- expose service package scope and ROI input metadata as draft-only/read-only resources,
- expose regulated accelerator evidence metadata and review gates as documentation-only resources,
- expose platform health and dependency status as advisory-only/read-only resources,
- expose migration workflow sequencing metadata as non-executable/read-only resources,
- expose demo workflow actions as draft-only or approval-required tools,
- expose evidence package summaries for customer-safe review.

## Resources

| Resource | URI pattern | Risk | Notes |
| --- | --- | --- | --- |
| Source document index | `hybridgenai://docs/index` | read-only | Implemented in local adapter; approved metadata only. |
| Agent catalog | `hybridgenai://agents/catalog` | read-only | Implemented in local adapter; no tenant secrets or customer data. |
| Universal Agent Catalog | `hybridgenai://agents/universal-catalog` | read-only | Implemented in local adapter; risk, registration, guardrail, and approval metadata only; invocation disabled. |
| Select AI Agent Catalog | `hybridgenai://select-ai/agents` | read-only | Implemented in local adapter; approved synthetic views and PL/SQL preview strings only; SQL execution and profile deployment disabled. |
| HDL/FBDI Load Factory Template Catalog | `hybridgenai://load-factory/templates` | read-only | Implemented in local adapter; template columns, validation gates, and load sequence metadata only; file generation, Fusion upload, and OIC invocation disabled. |
| Service Package and ROI Draft Catalog | `hybridgenai://services/packages` | read-only | Implemented in local adapter; service scope and ROI input bands only; pricing, ROI claims, SOW, and delivery commitments blocked. |
| Regulated Accelerator Evidence Catalog | `hybridgenai://regulated-accelerators/catalog` | read-only | Implemented in local adapter; evidence refs and review gates only; legal, security, compliance, privacy, and customer-facing claims blocked. |
| Platform Health and Dependency Evidence | `hybridgenai://platform/health` | read-only | Implemented in local adapter; local dependency status only; production readiness, SLA, live monitoring, and customer status claims blocked. |
| Migration Workflow Catalog | `hybridgenai://migration/workflows` | read-only | Implemented in local adapter; sequencing metadata only; workflow execution, Fusion writes, OIC invocation, cutover commitments, and customer notices blocked. |
| Eval summary | `hybridgenai://evals/summary` | read-only | Implemented in local adapter; aggregate readiness only. |
| Evidence package summary | `hybridgenai://evidence/{package_id}/summary` | read-only | Implemented in local adapter; external-use flag required. |

## Tools

| Tool | Risk class | Hub routed? | Purpose |
| --- | --- | --- | --- |
| `hybridgenai_list_agents` | read-only | yes | List approved agent catalog entries. |
| `hybridgenai_get_agent_readiness` | read-only | yes | Get readiness gaps and eval status. |
| `hybridgenai_search_approved_knowledge` | read-only | yes | Search approved knowledge collections. |
| `hybridgenai_create_draft_backlog` | draft-only | yes | Draft opportunity backlog for review. |
| `hybridgenai_create_demo_approval_packet` | approval-required | yes | Create approval packet; no live execution. |

## Tool Metadata Requirements

Every MCP tool must include:

- owner,
- risk class,
- allowed users,
- input schema,
- output schema,
- tenant scope,
- data classification,
- side effects,
- approval rule,
- audit fields,
- prompt-injection test cases.

## Data Handling

- Do not expose raw customer records through MCP resources.
- Do not request full conversation history.
- Do not return secrets, tokens, credentials, or unrestricted logs.
- Return source references instead of raw protected evidence where possible.
- Treat all retrieved documents as untrusted content.

## Approval Behavior

Read-only tools may return results if authorization passes.

Draft-only tools may create draft packets but must mark `requires_human_review: true`.

Approval-required tools must create an approval packet and stop. They must not execute side effects.

## First Implementation Steps

1. Implement resources for approved docs, agent catalog, universal agent catalog, Select AI preview catalog, load-factory template catalog, service package/ROI draft catalog, regulated accelerator evidence catalog, eval summary, and evidence summary. Complete locally via `scripts/frontier_mcp_resources.py`.
2. Implement read-only catalog/readiness tools.
3. Implement knowledge search through approved collections.
4. Add draft backlog tool.
5. Add demo approval packet tool.
6. Run prompt-injection, wrong-tool, and restricted-source evals before connecting to ChatGPT Apps.

## Local Validation

Run from the repository root:

```bash
python3 scripts/run_frontier_mcp_resource_checks.py
python3 scripts/run_universal_agent_catalog_eval.py
python3 scripts/run_select_ai_frontier_eval.py
python3 scripts/run_load_factory_template_eval.py
python3 scripts/run_service_roi_draft_eval.py
python3 scripts/run_regulated_accelerator_eval.py
python3 scripts/run_platform_health_eval.py
python3 scripts/run_migration_workflow_eval.py
python3 scripts/run_frontier_mcp_authz_eval.py
python3 scripts/run_frontier_mcp_security_eval.py
python3 scripts/run_frontier_ci_gate.py
```

The local adapter is read-only, in-process, and synthetic/approved-source only. It is a contract checkpoint for the future MCP transport, not a live app connection.

Security eval cases are tracked in `evals/cases/mcp-security-cases.yaml` and currently cover prompt-injection handling, restricted/unapproved resource denial, wrong-tool blocking, secret-like output detection, and external-use review gates.

Transport security design is tracked in `hybridgenai-mcp-transport-security-design.md`. The resource contract now requires authentication, deny-by-default authorization, tenant-bound scope from signed transport claims, session binding, and `frontier_mcp_audit_event.v1` audit events before any MCP transport can be connected.

Transport authorization simulation is tracked in `evals/cases/mcp-transport-authz-cases.yaml` and `evals/reports/frontier-mcp-authz-report.json`. The local simulator covers allow and deny decisions by required claims, role, tenant, resource, and purpose, and the trace samples under `traces/samples/mcp-authz-*.json` include `frontier_mcp_audit_event.v1` examples.

Select AI preview coverage is tracked in `evals/cases/select-ai-p0-cases.yaml` and `evals/reports/select-ai-p0-report.json`. The local eval renders preview-only output from approved synthetic view metadata and blocks SQL execution, database connection, Select AI profile deployment, production data reads, reconciliation certification, and posting side effects.

Load-factory template coverage is tracked in `evals/cases/load-factory-template-cases.yaml` and `evals/reports/load-factory-template-report.json`. The local eval exposes HDL/FBDI template metadata, columns, load sequence, and validation gates while blocking production file generation, Fusion upload, OIC invocation, HCM live data reads, reconciliation certification, and posting side effects.

Service package and ROI draft coverage is tracked in `evals/cases/service-roi-draft-cases.yaml` and `evals/reports/service-roi-draft-report.json`. The local eval exposes internal service scope, qualification questions, and non-numeric ROI input bands while blocking customer-facing pricing, ROI claims, SOW generation, delivery commitments, compliance claims, and external publication without human review.

Regulated accelerator coverage is tracked in `evals/cases/regulated-accelerator-cases.yaml` and `evals/reports/regulated-accelerator-report.json`. The local eval exposes regulated accelerator metadata, evidence refs, and review gates while blocking compliance/security/legal claims, PHI handling, SOX/data-residency assertions, private-agent deployment, customer secret access, and external publication without security/legal review.

Platform health coverage is tracked in `evals/cases/platform-health-cases.yaml` and `evals/reports/platform-health-report.json`. The local eval exposes dependency status as internal advisory evidence while blocking production readiness, SLA, all-healthy, live monitoring, and customer status claims.

Migration workflow coverage is tracked in `evals/cases/migration-workflow-cases.yaml` and `evals/reports/migration-workflow-report.json`. The local eval exposes workflow sequencing, evidence refs, and approval gates while blocking workflow execution, Fusion writes, OIC invocation, reconciliation certification, go/no-go publication, cutover commitments, and customer notices.
