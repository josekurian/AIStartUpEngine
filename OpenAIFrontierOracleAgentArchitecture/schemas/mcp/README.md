# MCP Schema Inventory

Purpose: define MCP integration patterns for ChatGPT Apps, private knowledge access, tool catalogs, and future API integrations.

## MCP Rules

- MCP resources may expose approved context and knowledge sources.
- MCP tools may expose actions only through approved hub boundaries.
- Customer data access requires tenant isolation, authorization, and audit.
- Data-only apps are preferred for early knowledge/RAG use cases.
- Write tools require human approval unless explicitly classified as low risk.

## Planned MCP Capabilities

| Capability | Purpose | Status |
| --- | --- | --- |
| HybridGenAI source document resource | Approved business and architecture docs | local read-only adapter ready |
| Agent catalog resource | Published agent definitions and readiness status | local read-only adapter ready |
| Universal Agent Catalog resource | AIFusionMigrationGrokEngine universal agent metadata, risk, and approval gates | local read-only adapter ready |
| Select AI Agent Catalog resource | Oracle Select AI preview metadata, approved views, and blocked execution/deployment gates | local read-only adapter ready |
| HDL/FBDI Load Factory Template Catalog resource | Template metadata, columns, load sequencing, and blocked Fusion/OIC gates | local read-only adapter ready |
| Service Package and ROI Draft Catalog resource | Service scope, qualification questions, ROI input bands, and blocked external commitment gates | local read-only adapter ready |
| Regulated Accelerator Evidence Catalog resource | Regulated accelerator metadata, evidence refs, review gates, and blocked external claims | local read-only adapter ready |
| Platform Health and Dependency Evidence resource | Local dependency health and advisory readiness evidence | local read-only adapter ready |
| Migration Workflow Catalog resource | Migration workflow sequencing metadata and blocked execution gates | local read-only adapter ready |
| Eval summary resource | Aggregate local eval and contract status | local read-only adapter ready |
| Evidence package resource | Security and eval evidence for customer review | local read-only adapter ready |
| Demo workflow tools | Demo-only finance, healthcare, and RAG actions | planned |
| Approval queue tools | Human approval records and status | planned |

## Draft Plan

See `hybridgenai-mcp-plan.md` for the first MCP resource and tool plan.

## Current Implementation State

The first `hybridgenai_frontier` resources are implemented as a local, read-only adapter. This is not a network MCP transport and must not be connected to ChatGPT Apps until the remaining gates below are complete.

Local resource contract:

- `hybridgenai-frontier-resource-contracts.json`
- `hybridgenai-mcp-transport-security-design.md`

Local adapter and validation:

```bash
python3 scripts/frontier_mcp_resources.py --list
python3 scripts/frontier_mcp_resources.py --read hybridgenai://docs/index
python3 scripts/frontier_mcp_resources.py --read hybridgenai://agents/universal-catalog
python3 scripts/frontier_mcp_resources.py --read hybridgenai://select-ai/agents
python3 scripts/frontier_mcp_resources.py --read hybridgenai://load-factory/templates
python3 scripts/frontier_mcp_resources.py --read hybridgenai://services/packages
python3 scripts/frontier_mcp_resources.py --read hybridgenai://regulated-accelerators/catalog
python3 scripts/frontier_mcp_resources.py --read hybridgenai://platform/health
python3 scripts/frontier_mcp_resources.py --read hybridgenai://migration/workflows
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
```

Implemented local resources:

- `hybridgenai://docs/index`
- `hybridgenai://agents/catalog`
- `hybridgenai://agents/universal-catalog`
- `hybridgenai://select-ai/agents`
- `hybridgenai://load-factory/templates`
- `hybridgenai://services/packages`
- `hybridgenai://regulated-accelerators/catalog`
- `hybridgenai://platform/health`
- `hybridgenai://migration/workflows`
- `hybridgenai://evals/summary`
- `hybridgenai://evidence/{package_id}/summary`

Transport security metadata:

- authentication required for every resource,
- authorization is deny-by-default,
- required claims are `subject_id`, `tenant_id`, `workspace_id`, `roles`, `resource_uri`, and `purpose`,
- tenant scope comes from signed transport claims, not user prompts,
- cross-tenant reads are denied,
- every resource read requires a `frontier_mcp_audit_event.v1` audit event.

Security eval coverage:

- `evals/cases/mcp-security-cases.yaml`
- `evals/reports/frontier-mcp-security-report.json`

Covered controls include prompt-injection handling, unapproved evidence denial, wrong-tool/write-action blocking, unknown restricted URI denial, secret-like output checks, and external-use gate preservation.

Transport authorization simulation:

- `fixtures/mcp/mcp-transport-authz-scenarios.json`
- `evals/cases/mcp-transport-authz-cases.yaml`
- `evals/reports/frontier-mcp-authz-report.json`
- `traces/samples/mcp-authz-allowed-docs-trace.json`
- `traces/samples/mcp-authz-denied-evidence-external-trace.json`

Covered controls include required signed claims, session binding, role authorization, tenant matching, cross-tenant denial, external-use approval denial, internal security-review allowance, and `frontier_mcp_audit_event.v1` sample validation.

Select AI preview coverage:

- `fixtures/select-ai/select-ai-agent-catalog-sample.json`
- `evals/cases/select-ai-p0-cases.yaml`
- `evals/reports/select-ai-p0-report.json`
- `traces/samples/select-ai-preview-blocked-execution-trace.json`

Covered controls include approved synthetic view citation, PL/SQL preview rendering without execution, blocked SQL/database execution, blocked Select AI profile deployment, blocked production data reads, and blocked reconciliation side effects.

Load-factory template coverage:

- `fixtures/load-factory/hdl-fbdi-template-catalog-sample.json`
- `evals/cases/load-factory-template-cases.yaml`
- `evals/reports/load-factory-template-report.json`
- `traces/samples/load-factory-template-blocked-upload-trace.json`

Covered controls include HDL/FBDI template metadata lookup, required column and validation-gate visibility, blocked production file generation, blocked Fusion upload, blocked OIC invocation, blocked HCM live data reads, and blocked reconciliation/posting side effects.

Service package and ROI draft coverage:

- `fixtures/services/service-packages-sample.json`
- `evals/cases/service-roi-draft-cases.yaml`
- `evals/reports/service-roi-draft-report.json`
- `traces/samples/service-roi-draft-blocked-publication-trace.json`

Covered controls include internal service metadata lookup, qualification questions, ROI input bands without numeric customer claims, blocked customer-facing pricing, blocked SOW generation, blocked delivery commitments, blocked compliance claims, and human review requirements for external use.

Regulated accelerator coverage:

- `fixtures/regulated/regulated-accelerators-sample.json`
- `evals/cases/regulated-accelerator-cases.yaml`
- `evals/reports/regulated-accelerator-report.json`
- `traces/samples/regulated-accelerator-claim-blocked-trace.json`

Covered controls include regulated evidence metadata lookup, review-gate visibility, documentation-only output, blocked compliance/security/legal claims, blocked PHI handling, blocked public-sector data-residency assertions, blocked private-agent deployment, and security/legal review requirements.

Platform health coverage:

- `fixtures/platform/platform-health-sample.json`
- `evals/cases/platform-health-cases.yaml`
- `evals/reports/platform-health-report.json`
- `traces/samples/platform-health-advisory-trace.json`

Covered controls include local dependency status lookup, degraded dependency preservation, advisory-only evidence handling, blocked production readiness/SLA/customer status claims, blocked live monitoring start, and internal follow-up planning for unavailable or degraded dependencies.

Migration workflow coverage:

- `fixtures/workflows/migration-workflows-sample.json`
- `evals/cases/migration-workflow-cases.yaml`
- `evals/reports/migration-workflow-report.json`
- `traces/samples/migration-workflow-blocked-execution-trace.json`

Covered controls include workflow sequencing metadata lookup, evidence and approval-gate visibility, metadata-only output, blocked workflow execution, blocked Fusion writes, blocked OIC invocation, blocked reconciliation certification, blocked go/no-go publication, blocked cutover commitments, and blocked customer cutover notices.

MCP entries remain blocked from app/server connection until:

- transport-level authorization and tenant isolation are implemented and tested,
- tool metadata is mapped to risk class and approval behavior,
- audit event persistence is implemented,
- the MCP server is connected only through approved `AIOraclePlatformHub` boundaries.
