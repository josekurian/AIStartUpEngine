# OpenAI Frontier MCP Tenant/Auth Transport Design Run

Run time: 2026-06-27 18:24:32 CDT

## Scope

Proceed with P3-007: add MCP tenant/auth metadata and transport design notes for session identity, tenant scope, authorization, and audit events.

No external commitments were made. No live systems were changed. No MCP server or app connector was started. This phase remains a local design and validation gate.

## Completed Items

- Added transport security metadata to `OpenAIFrontierOracleAgentArchitecture/schemas/mcp/hybridgenai-frontier-resource-contracts.json`.
- Added per-resource auth, tenant scope, data classification, and audit event metadata for all local MCP resources.
- Added `OpenAIFrontierOracleAgentArchitecture/schemas/mcp/hybridgenai-mcp-transport-security-design.md`.
- Updated `scripts/frontier_mcp_resources.py` so resource listings and reads expose contract metadata.
- Updated `scripts/run_frontier_mcp_resource_checks.py` with `MCP-TENANT-AUTH-AUDIT-METADATA-001`.
- Updated MCP inventory and plan docs with transport security requirements.
- Updated implementation task queue: P3-007 is local metadata checks passed / ready for security architecture review; P3-008 is now the next priority.

## Enforced Metadata

- Authentication required for every resource.
- Authorization is deny-by-default.
- Required claims: `subject_id`, `tenant_id`, `workspace_id`, `roles`, `resource_uri`, `purpose`.
- Tenant scope comes from signed transport claims, not user prompts.
- Cross-tenant reads are denied.
- Session binding is required.
- Resource reads require `frontier_mcp_audit_event.v1` audit events.

## Verification

- `python3 scripts/run_frontier_mcp_resource_checks.py`: passed 7/7.
- `python3 scripts/run_frontier_ci_gate.py`: passed 9/9.
- `python3 scripts/validate_frontier_evals.py`: passed.
- `python3 scripts/validate_frontier_contracts.py`: passed with 20 OpenAPI operations checked.
- `cd AIFusionMigrationEngine && python3 -m pytest -q`: passed 31 tests.

## Blockers

- MCP remains blocked from app/server connection until transport auth, tenant/session enforcement, authorization checks, and audit persistence are implemented.
- No live Hub adapter or production auth gateway was connected.

## Risks

- The current checks validate metadata and local adapter behavior, not actual network authentication.
- Audit requirements are specified, but no durable audit sink exists for MCP transport events.
- AIFusion pytest still emits the existing `.zprofile` FSL path warning and pytest-asyncio fixture-loop deprecation warning.

## Next Highest-Priority Architecture Tasks

1. Add MCP transport authorization simulation and audit event samples.
2. Add eval cases for allow/deny decisions by role, tenant, resource, and purpose.
3. Add sample `frontier_mcp_audit_event.v1` traces for allowed and denied resource reads.
4. Keep MCP app/server connection blocked until simulation and audit samples pass local gates.
