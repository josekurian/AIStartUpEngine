# OpenAPI Schema Inventory

Purpose: define GPT Actions and API front-door schemas for approved HybridGenAI workflows.

## Schema Rules

- OpenAPI schemas expose approved hub actions only.
- No schema may call a downstream engine directly when the action can route through `AIOraclePlatformHub`.
- Demo schemas must be clearly separated from production schemas.
- Write or transaction actions require human approval and audit event fields.
- Authentication requirements must be explicit.
- Parameters must use stable names that assistant instructions can reference.

## Planned Schemas

| Schema | Purpose | Status |
| --- | --- | --- |
| `hub-readonly-actions.yaml` | Read-only task status, readiness, catalog, and evidence queries | draft ready for architecture review |
| `demo-agent-actions.yaml` | Demo-mode finance, healthcare, and RAG workflows using synthetic data | draft ready for architecture review |
| `assessment-actions.yaml` | AI assessment and discovery packet generation | draft ready for architecture review |
| `approval-actions.yaml` | Human approval queue read/create/update actions | draft ready for architecture review |

## Contract Validation

Assistant-to-action alignment is tracked in `../action-contract-map.yaml`.

Run the static validation gate from the repository root:

```bash
python3 scripts/validate_frontier_contracts.py
```

The gate checks:

- OpenAPI version, bearer auth declaration, operation IDs, summaries, descriptions, tenant parameters, and standard error responses.
- Strict object schemas with `additionalProperties: false`.
- Assistant action maps that reference only operation IDs present in the current OpenAPI inventory.
- Assistant specs that list their schema-backed operation IDs exactly.

## Local Mock Hub Contract Gate

Run local Hub-compatible mock endpoint checks from the repository root:

```bash
python3 scripts/run_frontier_mock_hub_contracts.py
```

This gate exercises synthetic Finance, Healthcare, RAG, assessment, and approval queue paths through an in-process adapter. It does not make network calls or execute live-system actions.

The mock Hub contract gate covers every current OpenAPI `operationId` with at least one success path and one negative path. The coverage summary is written to:

- `evals/reports/frontier-mock-hub-contract-report.json`

Run the aggregate local Frontier gate from the repository root:

```bash
python3 scripts/run_frontier_ci_gate.py
```

The aggregate gate runs syntax checks, demo eval runners, mock Hub contract checks, eval validation, and OpenAPI contract validation.
