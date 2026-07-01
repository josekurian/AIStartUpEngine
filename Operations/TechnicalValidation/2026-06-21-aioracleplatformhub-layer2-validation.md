# AIOraclePlatformHub Layer 2 Validation

Validation date: 2026-06-21

## Summary

- Layer 2 is working as the primary runtime control plane.
- Full AIOraclePlatformHub test suite passed: 60 tests.
- Live local API smoke test passed against health, readiness, metrics, catalog, tools, MCP servers, workflows, request intake, workflow lookup, boundary denial, write-tool authorization, and dashboard serving.
- Direct internal engine channel requests are denied before adapter routing.
- Write-capable tool execution is gated with approval required.

## Scope Checked

| Capability | Result | Evidence |
| --- | --- | --- |
| Request intake | Passed | `POST /v1/requests` returned completed workflow. |
| Intent / workflow classification | Passed | Representative onboarding request classified as `integration_dry_run`. |
| Workflow state | Passed | Created workflow `workflow-4683889c81be` and retrieved it through `/v1/workflows/{workflow_id}`. |
| Idempotency and persistence coverage | Passed | Covered by full test suite. |
| Audit events | Passed | Covered by full test suite and existing JSONL audit store. |
| Readiness | Passed | `GET /v1/readiness` returned ready. |
| Metrics | Passed | `GET /v1/metrics` returned counters and latency sections. |
| Customer dashboard | Passed | `GET /` served the customer console/dashboard. |
| MCP/tool registry | Passed | `GET /v1/tools` returned 22 tools; `GET /v1/mcp-servers` returned 6 servers. |
| Adapter routing | Passed | Representative request routed through `AISecurityEngine`, `AIRulesEngineO`, `AIMemoryEngine`, `AIAgentFactory`, and `AIOICEngine`. |
| Boundary guard | Passed | Direct `engine_direct` channel request was denied with no engines used. |
| Approval gating | Passed | `POST /v1/tools/oic.run.execute/authorize` returned `approval_required`. |

## Test Results

Command run in `/Users/josekurian/AIOraclePlatformHub`:

```bash
python3 -m pytest
```

Result:

```text
60 passed in 2.11s
```

## Live Smoke Test Results

Local service started with:

```bash
PYTHONPATH=src python3 -m uvicorn aioracleplatformhub.api:app --host 127.0.0.1 --port 8765
```

Endpoint results:

| Endpoint | Result |
| --- | --- |
| `GET /health` | 200, status `ok` |
| `GET /v1/readiness` | 200, status `ready` |
| `GET /v1/metrics` | 200, counters and latency present |
| `GET /v1/catalog` | 200, 6 engines present |
| `GET /v1/tools` | 200, 22 tools present |
| `GET /v1/mcp-servers` | 200, 6 MCP servers present |
| `GET /v1/workflows` | 200, workflow list returned |
| `POST /v1/requests` | 200, completed `integration_dry_run` workflow |
| `GET /v1/workflows/{workflow_id}` | 200, created workflow retrieved |
| `GET /` | 200, customer dashboard served |

## Representative Request Result

Prompt:

```text
Automate employee onboarding across Fusion HCM and OIC.
```

Result:

| Field | Value |
| --- | --- |
| Status | `completed` |
| Workflow type | `integration_dry_run` |
| Workflow ID | `workflow-4683889c81be` |
| Engines used | `AISecurityEngine`, `AIRulesEngineO`, `AIMemoryEngine`, `AIAgentFactory`, `AIOICEngine` |
| Governance agents used | `hub_boundary_guard.v1`, `security_compliance_verifier.v1`, `request_correction_agent.v1` |

## Boundary And Approval Checks

| Check | Result |
| --- | --- |
| Direct internal engine channel | Denied with `boundary_decision = deny`; no engines used. |
| Write-capable OIC tool authorization | Returned `approval_required = true`. |

## Operational Note

The README command `python3 -m uvicorn aioracleplatformhub.api:app --reload` requires the package to be installed first with `python3 -m pip install -e ".[dev]"`. Without installation, start locally with `PYTHONPATH=src` from the project root.

## Conclusion

AIOraclePlatformHub is working as Layer 2 for the current local baseline. It is ready to remain the required entry point for customer-facing requests and the controlled adapter layer for backend engines.

## 2026-06-22 Local Model Addendum

The shared local Ollama baseline is available for backend cost reduction:

| Model | Size | Backend use |
| --- | --- | --- |
| `phi4:14b` | 9.1 GB | Extraction, code, reasoning, migration mapping. |
| `llama3.1:latest` | 4.9 GB | Summarization and synthesis. |
| `llama3.2:3b` | 2.0 GB | Classification and fast routing. |
| `nomic-embed-text:latest` | 274 MB | Embeddings and local retrieval. |

Future hub validation should confirm local-first route selection, route audit metadata, and blocked or approved behavior for paid hosted fallback.
