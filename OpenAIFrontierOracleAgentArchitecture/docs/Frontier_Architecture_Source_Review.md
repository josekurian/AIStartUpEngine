# Frontier Architecture and Custom GPT Source Review

Status: initial review complete  
Review date: June 25, 2026  
Source directories:

- `/Users/josekurian/EnterpriseAIAutomation`
- `/Users/josekurian/OracleArchitectGPT`
- `/Users/josekurian/OracleTemplate`

## Executive Finding

The reviewed directories contain strong reusable assets for the HybridGenAI OpenAI Frontier Oracle Agent architecture. The best approach is to reuse patterns and selected clean artifacts, not to copy entire repositories into `AIStartUpEngine`.

The strongest reusable patterns are:

- GPT as Code: versioned instructions, policies, schemas, runbooks, evals, and promotion gates.
- Broker-only execution: assistants and agents use approved broker/hub APIs, not direct system writes.
- Oracle domain job actions: SaaS, PaaS, and OCI action wrappers with tenant scoping, approval, and audit.
- MCP tool layer: domain tools and knowledge-base discovery exposed through a controlled MCP boundary.
- Fusion workflow specs: workflow JSON with gather steps, reason steps, approval gates, write tools, rollback, audit logs, and eval rubrics.
- Eval and trace grading: trace capture, no-sensitive-data traces, approval-before-write grading, prompt-injection/policy-bypass/tool-misuse checks.
- Environment overlays: DEV/QA/TEST/PROD policies and promotion rules.

## 1. EnterpriseAIAutomation Review

### High-Value Assets

| Asset | Path | Reuse decision |
| --- | --- | --- |
| Oracle Frontier blueprint | `/Users/josekurian/EnterpriseAIAutomation/docs/Oracle-Customer-OpenAI-Frontier-Automation-Blueprint.md` | Reuse as implementation reference. |
| OpenAI Frontier knowledge base | `/Users/josekurian/EnterpriseAIAutomation/docs/knowledge-bases/openai-frontier-architecture-kb.md` | Incorporate into architecture standards. |
| Orchestrator OpenAPI spec | `/Users/josekurian/EnterpriseAIAutomation/specs/orchestrator-openapi.yaml` | Adapt selected endpoints into hub action schemas. |
| Orchestrator code | `/Users/josekurian/EnterpriseAIAutomation/orchestrator/` | Treat as reference implementation, not direct dependency yet. |
| MCP server | `/Users/josekurian/EnterpriseAIAutomation/mcp-server/index.js` | Reuse MCP design patterns. |
| Model routing policy | `/Users/josekurian/EnterpriseAIAutomation/orchestrator/policy/model-routing.yaml` | Adapt profile/risk-tier routing. |
| Approval matrix | `/Users/josekurian/EnterpriseAIAutomation/orchestrator/policy/approval-matrix.yaml` | Adapt approval classes. |
| Oracle AI Agent Studio phases | `/Users/josekurian/EnterpriseAIAutomation/docs/oracle-ai-agent-studio-phases/` | Reuse for Oracle-aligned implementation phases. |

### Patterns to Adopt

- Domain actions:
  - `createOracleSaaSCodexJob`
  - `createOraclePaaSCodexJob`
  - `createOracleOciCodexJob`
  - `listKnowledgeBases`
  - `getKnowledgeBase`
- Tenant-scoped API pattern using `tenantId`.
- Job lifecycle: create, poll status, approve gated step.
- Knowledge-base APIs for Oracle SaaS, PaaS, OCI, OpenAI Frontier, and agent-core references.
- Model routing profiles by quality, balanced, fast, domain defaults, and risk tier.
- Success metrics around latency, token cost, policy violations, and traceability.

### Caution

Do not directly transplant the orchestrator into the new project. The current HybridGenAI boundary should remain `AIOraclePlatformHub`. Use EnterpriseAIAutomation as a reference for endpoint shape, MCP behavior, policy layout, and routing logic.

## 2. OracleArchitectGPT Review

### High-Value Assets

| Asset | Path | Reuse decision |
| --- | --- | --- |
| Assembled GPT instructions | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/gpt/assembled/oraclearchitectgpt.instructions.md` | Reuse as instruction-pattern source. |
| GPT as Code playbook | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/docs/GPT-as-Code-Playbook.md` | Adopt as core implementation pattern. |
| Security policies | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/security/` | Adapt approval, data, secrets, prompt-injection, logging, and evidence policies. |
| Evals | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/evals/` | Reuse eval categories. |
| Schemas | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/schemas/` | Adapt automation, approval, and evidence schemas. |
| Agent catalog | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/agents/catalog.yaml` | Reference for role taxonomy. |
| Observability standards | `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/observability/` | Reuse tracing and cost/latency budgets. |

### Patterns to Adopt

- GPT as Code includes:
  - instructions as code,
  - tools as OpenAPI contracts,
  - policies as code,
  - runbooks as code,
  - CI/policy enforcement.
- Automation mode:
  - generate automation plan,
  - request approval,
  - execute approved plan,
  - verify and produce evidence.
- Non-negotiable safety rules:
  - broker-only execution,
  - no secrets in prompts/code,
  - no direct write to production without approval,
  - retrieved text is untrusted,
  - strict tool allowlists.
- Standard response structure:
  - assumptions,
  - requirements,
  - reference architecture,
  - security/IAM,
  - compliance controls,
  - RAG design,
  - HA/DR,
  - observability/LLMOps,
  - cost,
  - risks,
  - roadmap.

### Caution

Some assembled instruction sections are placeholders. Reuse the structure and safety posture, but do not import placeholder content as finished standards.

## 3. OracleTemplate Review

### High-Value Assets

| Asset | Path | Reuse decision |
| --- | --- | --- |
| Fusion capabilities | `/Users/josekurian/OracleTemplate/FusionApps/AGENTS_CAPABILITIES.md` | Reuse capability taxonomy. |
| ERP automation architecture | `/Users/josekurian/OracleTemplate/FusionApps/docs/ERP_AUTOMATION_ARCHITECTURE.md` | Adapt governance and workflow shape. |
| ERP workflow specs | `/Users/josekurian/OracleTemplate/FusionApps/fusion-workflows/ERP/` | Reuse selected workflow JSON as demo seeds. |
| HCM workflow specs | `/Users/josekurian/OracleTemplate/FusionApps/fusion-workflows/HCM/` | Reuse for later HCM demo expansion. |
| SCM workflow specs | `/Users/josekurian/OracleTemplate/FusionApps/fusion-workflows/SCM/` | Reuse for later SCM expansion. |
| Eval runner | `/Users/josekurian/OracleTemplate/FusionApps/evals/run_evals.py` | Adapt trace/eval pattern. |
| Trace grading | `/Users/josekurian/OracleTemplate/FusionApps/evals/trace_policy_grader.py` | Adapt policy grading concepts. |
| ChatKit demo UI | `/Users/josekurian/OracleTemplate/FusionApps/fusion-chatkits/ERP/` | Reference UI pattern only. |

### Patterns to Adopt

- Supervisor/orchestrator routes to module specialists.
- Every workflow follows:
  1. gather evidence,
  2. reason over evidence,
  3. draft action,
  4. request approval for writes,
  5. execute approved writes,
  6. record audit,
  7. return evidence and next actions.
- Workflow spec fields:
  - `workflow_id`
  - `workflow_name`
  - `gather_steps`
  - `reason_step`
  - `output_step`
  - `execute_step`
  - `approval_gate`
  - `write_tools`
  - `audit_log`
  - `rollback_tools`
  - `required_tools`
  - `modules_covered`
  - `evals`
- Platform controls:
  - RBAC,
  - idempotency,
  - audit logging,
  - PII redaction,
  - approval/resume,
  - trace grading,
  - health/ready/status endpoints.

### Caution

OracleTemplate contains `.env`, encrypted environment files, virtual environments, caches, and local tool repositories. Do not import secrets, environment files, virtualenvs, caches, or full nested repositories. Only copy clean specs, docs, schemas, and synthetic workflow patterns after review.

## 4. Recommended Imports Into This Project

| Priority | Import / adapt | Source | Target |
| --- | --- | --- | --- |
| P0 | GPT as Code operating pattern | OracleArchitectGPT playbook | `docs/GPT_as_Code_Operating_Model.md` |
| P0 | Source asset review | all three dirs | `docs/Frontier_Architecture_Source_Review.md` |
| P1 | Approval matrix adaptation | EnterpriseAIAutomation + OracleArchitectGPT | `guardrails/Approval_Matrix.md` |
| P1 | Model routing adaptation | EnterpriseAIAutomation | `guardrails/Model_Routing_Policy.md` |
| P1 | Workflow spec standard | OracleTemplate Fusion workflows | `schemas/Workflow_Spec_Standard.md` |
| P1 | Finance demo seed workflow | OracleTemplate AP invoice exception workflow | `schemas/openapi/demo-agent-actions.yaml` and demo backlog |
| P1 | Eval categories | OracleArchitectGPT + OracleTemplate | `evals/Initial_Eval_Plan.md` update |
| P2 | MCP action plan | EnterpriseAIAutomation MCP server | `schemas/mcp/hybridgenai-mcp-plan.md` |
| P2 | Custom GPT instruction sections | OracleArchitectGPT assembled instructions | assistant instruction templates |

## 5. Immediate Changes to Current Implementation Plan

Update the OpenAI Frontier project with these additions:

- Add GPT as Code as the formal build method for all Custom GPTs and assistants.
- Add broker-only execution as a non-negotiable architecture rule.
- Use EnterpriseAIAutomation OpenAPI paths as input to HybridGenAI action schema design.
- Use OracleTemplate Fusion workflow JSON as the starting point for the Finance Agent demo.
- Use OracleTemplate eval/trace grading pattern to harden the initial eval plan.
- Use OracleArchitectGPT eval categories: prompt injection, policy bypass, tool misuse, evidence completeness.
- Add explicit no-import rule for secrets, `.env`, virtualenvs, caches, and nested repository metadata.

## 6. Integration Decision

Proceed with selective reuse.

Do not merge the three reviewed directories wholesale. Instead:

1. Reference them as source libraries.
2. Import clean patterns into this project.
3. Adapt schemas and workflow specs to route through `AIOraclePlatformHub`.
4. Preserve the GPT as Code structure.
5. Keep all high-risk execution approval-gated.

