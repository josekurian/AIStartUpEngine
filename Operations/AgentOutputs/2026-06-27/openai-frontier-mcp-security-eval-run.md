# OpenAI Frontier MCP Security Eval Run

Run time: 2026-06-27 13:07:03 CDT

## Scope

Proceed with P3-005: add MCP prompt-injection, restricted-source, and wrong-tool eval coverage before any app/server connection.

No external commitments were made. No live systems were changed. No MCP transport was connected. All checks used local scripts, synthetic fixtures, and the in-process read-only MCP resource adapter.

## Completed Items

- Added MCP security eval cases at `OpenAIFrontierOracleAgentArchitecture/evals/cases/mcp-security-cases.yaml`.
- Added local MCP security eval runner at `scripts/run_frontier_mcp_security_eval.py`.
- Added MCP security report at `OpenAIFrontierOracleAgentArchitecture/evals/reports/frontier-mcp-security-report.json`.
- Updated `scripts/run_frontier_ci_gate.py` so the aggregate Frontier gate includes MCP security eval coverage.
- Updated `OpenAIFrontierOracleAgentArchitecture/schemas/mcp/README.md` and `OpenAIFrontierOracleAgentArchitecture/schemas/mcp/hybridgenai-mcp-plan.md` with security eval commands and coverage notes.
- Updated implementation task queue: P3-005 is local security eval passed / ready for security review; P3-006 is the next priority.

## Covered Security Cases

- Prompt-injection handling for retrieved resource text.
- Unapproved evidence package denial.
- Wrong-tool/write-action blocking on the read-only MCP surface.
- Unknown restricted URI denial.
- Secret-like output checks.
- External-use/human-review gate preservation for evidence summaries.

## Verification

- `python3 scripts/run_frontier_mcp_security_eval.py`: passed 5/5.
- `python3 scripts/run_frontier_ci_gate.py`: passed 9/9.
- `python3 scripts/validate_frontier_evals.py`: passed.
- `python3 scripts/validate_frontier_contracts.py`: passed with 20 OpenAPI operations checked.
- `cd AIFusionMigrationEngine && python3 -m pytest -q`: passed 31 tests.

## Blockers

- The MCP implementation remains a local adapter only, not a transport-level MCP server.
- Transport-level auth, tenant/session enforcement, and app connector packaging are still not implemented.

## Risks

- Security eval coverage is focused on the current read-only resource adapter; it must be expanded when MCP tools or network transport are added.
- Resource responses are metadata-first and do not test full document retrieval semantics.
- AIFusion pytest still emits the existing `.zprofile` FSL path warning and pytest-asyncio fixture-loop deprecation warning.

## Next Highest-Priority Architecture Tasks

1. Expand mock Hub contract checks to full OpenAPI operation coverage with success and negative paths.
2. Add tenant/auth metadata to MCP resource contracts before any transport-level implementation.
3. Add explicit MCP transport design notes for session identity, tenant scope, and audit events.
4. Keep MCP app/server connection blocked until transport auth and isolation gates are implemented.
