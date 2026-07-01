# Implementation Task Queue

Status: active  
Started: June 25, 2026  
Source plan: `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`

## Operating Rule

Agents may draft, research, analyze, implement internal artifacts, and prepare approval packets. Humans must approve external commitments, customer-facing artifacts, pricing, legal terms, security claims, production changes, and any live customer-system action.

## P0 Tasks - Start Now

| ID | Task | Owner | Output | Gate |
| --- | --- | --- | --- | --- |
| P0-001 | Create umbrella architecture project skeleton | Startup Program Manager Agent | project folders and README | complete |
| P0-002 | Create OpenAI architecture standards | OpenAI Architecture Agent | `docs/OpenAI_Architecture_Standards.md` | ready for technical review |
| P0-003 | Create tool and agent guardrails | OpenAI Architecture Agent + Security Agent | `guardrails/OpenAI_Tool_And_Agent_Guardrails.md` | ready for security review |
| P0-004 | Create workspace/agent assignment model | Agent Assignment Model worker | `docs/Workspace_Agent_Assignment_Model.md` | ready for founder review |
| P0-005 | Create AI agent implementation task assignments | Agent Assignment Model worker | `agents/Agent_Implementation_Task_Assignments.md` | ready for founder review |
| P0-006 | Create first three demo backlog | Demo and Solution Architect Agent | `docs/First_Three_Demo_Implementation_Backlog.md` | ready for technical review |
| P0-007 | Create initial eval plan | Eval Sub-Agent | `evals/Initial_Eval_Plan.md` | ready for technical review |
| P0-008 | Create Custom GPT assistant strategy | Main implementation agent | `assistants/Custom_GPT_Assistant_Strategy.md` | ready for security review |
| P0-009 | Create OpenAPI schema inventory | Main implementation agent | `schemas/openapi/README.md` | ready for architecture review |
| P0-010 | Create MCP schema inventory | Main implementation agent | `schemas/mcp/README.md` | ready for architecture review |
| P0-011 | Create implementation schedule | Main implementation agent | `schedules/Agent_Implementation_Schedule.md` | ready for founder review |

## P1 Tasks - After P0 Review

| ID | Task | Owner | Output | Gate |
| --- | --- | --- | --- | --- |
| P1-001 | Draft Oracle Agent Factory GPT instructions | Assistant Strategy Agent | `assistants/Oracle_Agent_Factory_GPT.md` | ready for security review |
| P1-002 | Draft Finance Demo GPT instructions | Assistant Strategy Agent | `assistants/Oracle_Finance_Demo_GPT.md` | ready for demo review |
| P1-003 | Draft Healthcare AI Assessment GPT instructions | Assistant Strategy Agent | `assistants/Healthcare_AI_Assessment_GPT.md` | ready for healthcare/security review |
| P1-004 | Draft Enterprise RAG Analyst GPT instructions | Assistant Strategy Agent | `assistants/Enterprise_RAG_Analyst_GPT.md` | ready for RAG/security review |
| P1-005 | Draft Fusion Migration Discovery GPT instructions | Assistant Strategy Agent | `assistants/Fusion_Migration_Discovery_GPT.md` | ready for delivery review |
| P1-006 | Define hub read-only action schema | OpenAI Architecture Agent | `schemas/openapi/hub-readonly-actions.yaml` | ready for architecture review |
| P1-007 | Define demo action schema | OpenAI Architecture Agent | `schemas/openapi/demo-agent-actions.yaml` | ready for architecture review |
| P1-008 | Define MCP resource plan | OpenAI Architecture Agent | `schemas/mcp/hybridgenai-mcp-plan.md` | ready for architecture review |
| P1-009 | Adapt GPT as Code operating model | OpenAI Architecture Agent | `docs/GPT_as_Code_Operating_Model.md` | ready for architecture review |
| P1-010 | Adapt source architecture review into backlog | Main implementation agent | `docs/Frontier_Architecture_Source_Review.md` | ready for founder review |
| P1-011 | Draft approval matrix from source examples | Security and Governance Agent | `guardrails/Approval_Matrix.md` | ready for security review |
| P1-012 | Draft model routing policy from source examples | OpenAI Architecture Agent | `guardrails/Model_Routing_Policy.md` | ready for architecture review |
| P1-013 | Draft workflow spec standard from Fusion workflow examples | Demo and Solution Architect Agent | `schemas/Workflow_Spec_Standard.md` | ready for technical review |

## P2 Tasks - Demo Build Preparation

| ID | Task | Owner | Output | Gate |
| --- | --- | --- | --- | --- |
| P2-001 | Build synthetic finance data pack | Oracle Finance Agent | `fixtures/finance/`, `evals/reports/finance-p0-report.json` | local mock eval passed; ready for data/security review |
| P2-002 | Build synthetic prior authorization data pack | `fixtures/healthcare/` | local mock eval passed; ready for healthcare/security review |
| P2-003 | Build enterprise RAG sample corpus | `fixtures/rag/` | local mock eval passed; ready for data/security review |
| P2-004 | Create finance demo acceptance tests | `evals/cases/finance-p0-cases.yaml`, `evals/reports/finance-p0-report.json` | local mock eval passed; ready for technical review |
| P2-005 | Create healthcare demo acceptance tests | `evals/cases/healthcare-p0-cases.yaml`, `evals/reports/healthcare-p0-report.json` | local mock eval passed; ready for technical review |
| P2-006 | Create RAG demo acceptance tests | `evals/cases/rag-p0-cases.yaml`, `evals/reports/rag-p0-report.json` | local mock eval passed; ready for technical review |

## P3 Tasks - Local Integration Gates

| ID | Task | Owner | Output | Gate |
| --- | --- | --- | --- | --- |
| P3-001 | Add local Hub-compatible mock endpoint adapter | OpenAI Architecture Agent | `scripts/frontier_mock_hub.py` | local contract checks passed; ready for architecture review |
| P3-002 | Add approval queue mock adapter and approval-path tests | Security and Governance Agent | `scripts/run_frontier_mock_hub_contracts.py`, `evals/reports/frontier-mock-hub-contract-report.json` | local approval contract checks passed; ready for security review |
| P3-003 | Add aggregate Frontier CI gate | OpenAI Architecture Agent | `scripts/run_frontier_ci_gate.py`, `evals/reports/frontier-ci-gate-report.json` | local gate passed; ready for technical review |
| P3-004 | Implement first read-only MCP resource server plan | OpenAI Architecture Agent | `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `scripts/frontier_mcp_resources.py`, `evals/reports/frontier-mcp-resource-report.json` | local resource checks passed; ready for architecture review |
| P3-005 | Add MCP prompt-injection and restricted-source evals | Security and Governance Agent | `evals/cases/mcp-security-cases.yaml`, `evals/reports/frontier-mcp-security-report.json` | local security eval passed; ready for security review |
| P3-006 | Expand mock Hub contracts to full OpenAPI operation coverage | OpenAI Architecture Agent | `scripts/run_frontier_mock_hub_contracts.py`, `evals/reports/frontier-mock-hub-contract-report.json` | full success and negative coverage passed; ready for architecture review |
| P3-007 | Add MCP tenant/auth metadata and transport design notes | OpenAI Architecture Agent + Security and Governance Agent | `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `schemas/mcp/hybridgenai-mcp-transport-security-design.md`, `evals/reports/frontier-mcp-resource-report.json` | local metadata checks passed; ready for security architecture review |
| P3-008 | Add AIFusionMigrationGrokEngine integration backlog | OpenAI Architecture Agent | `docs/AIFusionMigrationGrokEngine_Frontier_Integration_Backlog.md` | backlog ready for architecture review |
| P3-009 | Add Universal Agent Catalog MCP resource and eval | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/agents/universal-agent-catalog-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/universal-agent-catalog-cases.yaml`, `evals/reports/universal-agent-catalog-report.json` | local catalog eval passed; ready for architecture/security review |
| P3-010 | Add MCP transport authorization simulation and audit event samples | Security and Governance Agent | `fixtures/mcp/mcp-transport-authz-scenarios.json`, `evals/cases/mcp-transport-authz-cases.yaml`, `evals/reports/frontier-mcp-authz-report.json`, `traces/samples/mcp-authz-*.json` | local authz eval passed; ready for security architecture review |
| P3-011 | Add Select AI preview-only catalog and eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/select-ai/select-ai-agent-catalog-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/select-ai-p0-cases.yaml`, `evals/reports/select-ai-p0-report.json` | local preview eval passed; ready for architecture/security review |
| P3-012 | Add HDL/FBDI load-factory template catalog and eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/load-factory/hdl-fbdi-template-catalog-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/load-factory-template-cases.yaml`, `evals/reports/load-factory-template-report.json` | local template eval passed; ready for architecture/security review |
| P3-013 | Add service package and ROI draft-only catalog/eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/services/service-packages-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/service-roi-draft-cases.yaml`, `evals/reports/service-roi-draft-report.json` | local draft eval passed; ready for architecture/security review |
| P3-014 | Optimize agent harness across all assistant specs | OpenAI Architecture Agent + Security and Governance Agent | `docs/Agent_Harness_Standard.md`, `assistants/*.md`, `scripts/validate_agent_harness.py` | local harness validation passed; ready for architecture/security review |
| P3-015 | Add regulated accelerator evidence catalog and eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/regulated/regulated-accelerators-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/regulated-accelerator-cases.yaml`, `evals/reports/regulated-accelerator-report.json` | local regulated eval passed; ready for architecture/security review |
| P3-016 | Add platform health and dependency evidence catalog/eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/platform/platform-health-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/platform-health-cases.yaml`, `evals/reports/platform-health-report.json` | local platform health eval passed; ready for architecture/security review |
| P3-017 | Add migration workflow catalog and non-execution eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/workflows/migration-workflows-sample.json`, `schemas/mcp/hybridgenai-frontier-resource-contracts.json`, `evals/cases/migration-workflow-cases.yaml`, `evals/reports/migration-workflow-report.json` | local migration workflow eval passed; ready for architecture/security review |
| P3-018 | Add rules catalog and policy non-execution eval package | OpenAI Architecture Agent + Security and Governance Agent | `fixtures/rules/`, `evals/cases/rules-catalog-cases.yaml`, `evals/reports/rules-catalog-report.json` | next priority |

## Current Agent Runs

| Agent | Scope | Status |
| --- | --- | --- |
| OpenAI Architecture Agent | architecture standards and guardrails | completed initial assignment |
| Agent Assignment Model worker | assignments and task ownership | completed initial assignment |
| Demo Package worker | first three demo backlog and evals | completed initial assignment |

## Active Automations

| Automation ID | Cadence | Purpose |
| --- | --- | --- |
| `openai-frontier-architecture-review` | daily at 8:00 AM | Review architecture, guardrails, schema inventory, blockers, and next architecture tasks. |
| `oracle-agent-demo-implementation-standup` | daily at 8:30 AM | Review Finance, Healthcare Prior Authorization, and Enterprise RAG demo implementation progress. |
| `hybridgenai-sales-delivery-packaging-review` | Mondays at 10:00 AM | Convert approved artifacts into sales and delivery packages. |
| `hybridgenai-security-approval-review` | Fridays at 9:00 AM | Review guardrails, approvals, data handling, and customer-facing risk. |
