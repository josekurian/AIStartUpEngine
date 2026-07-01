# HybridGenAI MCP Transport Security Design

Status: P3 local design gate  
Server label: `hybridgenai_frontier`

## Purpose

Define the authentication, tenant isolation, authorization, session binding, and audit controls required before the local read-only MCP resource adapter can become a transport-level MCP server or ChatGPT App connection.

This document is a design gate only. It does not approve a live MCP server, app connector, customer data access, or production deployment.

## Connection Rule

The `hybridgenai_frontier` MCP server must remain disconnected from ChatGPT Apps and external clients until:

1. Transport authentication is implemented and tested.
2. Tenant and workspace scope come from signed transport claims, not user prompts.
3. Authorization decisions are deny-by-default and routed through `AIOraclePlatformHub` or an approved auth gateway.
4. Every resource read writes an audit event using `frontier_mcp_audit_event.v1`.
5. Prompt-injection, restricted-source, wrong-tool, and cross-tenant tests pass.

## Identity Model

Accepted identity sources:

- `chatgpt_workspace_user`
- `approved_service_principal`

Required claims:

- `subject_id`
- `tenant_id`
- `workspace_id`
- `roles`
- `resource_uri`
- `purpose`

The transport layer must validate identity server-side. Resource payloads must never include tokens, secrets, raw auth headers, or credential material.

## Tenant Isolation

Tenant scope is tenant-bound for every current resource.

Rules:

- `tenant_id` must come from a signed transport claim.
- `tenant_id` supplied in a user prompt is untrusted.
- Cross-tenant reads are denied by default.
- Shared internal evidence must still be resolved through the caller tenant/workspace policy before release.

## Authorization Model

Authorization is required for every resource list and read.

Decision point:

- `AIOraclePlatformHub` or approved auth gateway.

Default:

- Deny unless identity, tenant, workspace, role, resource URI, and purpose are all valid.

Current role minimums:

| Resource | Allowed roles | Approval behavior |
| --- | --- | --- |
| `hybridgenai://docs/index` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata |
| `hybridgenai://agents/catalog` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata |
| `hybridgenai://agents/universal-catalog` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata; invocation disabled |
| `hybridgenai://select-ai/agents` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata; SQL execution and profile deployment disabled |
| `hybridgenai://load-factory/templates` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata; file generation, Fusion upload, and OIC invocation disabled |
| `hybridgenai://services/packages` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata; customer-facing pricing, ROI, SOW, and delivery commitments blocked |
| `hybridgenai://regulated-accelerators/catalog` | founder, architecture_reviewer, security_reviewer | no approval required for internal metadata; external regulated claims require security/legal review |
| `hybridgenai://platform/health` | founder, architecture_reviewer, security_reviewer | no approval required for internal advisory metadata; production-readiness/SLA claims blocked |
| `hybridgenai://migration/workflows` | founder, architecture_reviewer, security_reviewer | no approval required for internal sequencing metadata; workflow execution, Fusion writes, OIC invocation, cutover commitments, and customer notices blocked |
| `hybridgenai://evals/summary` | founder, architecture_reviewer, security_reviewer | no approval required for internal aggregate status |
| `hybridgenai://evidence/{package_id}/summary` | founder, security_reviewer | external-use review gate required |

## Session Binding

Every request must bind:

- `session_id`
- `subject_id`
- `tenant_id`
- `workspace_id`
- `resource_uri`

Conversation history is not required for resource authorization and should not be requested by the MCP server.

## Audit Event

Every resource list/read must emit an audit event with schema version `frontier_mcp_audit_event.v1`.

Required fields:

- `event_id`
- `timestamp`
- `server_label`
- `resource_uri`
- `subject_id`
- `tenant_id`
- `workspace_id`
- `decision`
- `risk_class`
- `data_classification`
- `trace_id`

Audit retention remains safe-summary-only until a reviewed evidence retention policy exists.

## Local Authorization Simulation

The local transport authorization gate is implemented as an in-process simulation, not a live MCP transport.

Validation artifacts:

- `fixtures/mcp/mcp-transport-authz-scenarios.json`
- `evals/cases/mcp-transport-authz-cases.yaml`
- `evals/reports/frontier-mcp-authz-report.json`
- `traces/samples/mcp-authz-allowed-docs-trace.json`
- `traces/samples/mcp-authz-denied-evidence-external-trace.json`

Covered decisions:

- allow valid internal read with signed claims, matching tenant, allowed role, and internal purpose,
- deny missing required claims,
- deny role mismatch,
- deny cross-tenant read even if prompted by the user,
- deny external evidence use without human approval,
- allow internal security review while preserving external-use and human-review gates.

## Non-Goals

- No live customer-system action.
- No write tools.
- No raw customer record exposure.
- No direct bypass of `AIOraclePlatformHub`.
- No external-use security, privacy, legal, pricing, or customer-specific claims without human approval.
