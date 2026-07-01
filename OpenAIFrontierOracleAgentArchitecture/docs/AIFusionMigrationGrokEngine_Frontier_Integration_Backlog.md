# AIFusionMigrationGrokEngine Frontier Integration Backlog

Status: P3 integration backlog  
Created: 2026-06-27  
Source review: `Operations/AgentOutputs/2026-06-27/localhost-8140-feature-review-for-openai-frontier.md`

## Purpose

Translate the local `AIFusionMigrationGrokEngine Control Tower` capabilities into a controlled Frontier backlog for OpenAI-facing assistants, GPT Actions, MCP resources, evals, guardrails, and approval gates.

This backlog does not approve live app connection, production data access, database mutation, customer-facing claims, pricing, or external commitments.

## Source Feature Inventory

Read-only local review found:

- 344 OpenAPI paths.
- 13 roadmap phases from P0 through P12.
- 7 engine capabilities.
- 18 approved core agents.
- 129 universal agents across 13 families and 9 categories.
- 20 Oracle Select AI agents.
- 228 HDL/FBDI load-factory templates.
- 4 service packages.
- 4 regulated accelerator entries.
- 5 special AI service workspaces.
- Health status was degraded in the local environment.

## Integration Rule

Frontier should not mirror the full localhost API as callable actions.

Every candidate capability must be assigned to exactly one class:

- read-only resource,
- draft-only action,
- approval-required action,
- explicitly blocked live action.

Promotion requires synthetic fixtures, eval cases, trace samples, contract checks, and human review for external/customer-facing content.

## Candidate Read-Only Resources

| ID | Resource | Source shape | Purpose | Guardrail |
| --- | --- | --- | --- | --- |
| GROK-RO-001 | `hybridgenai://agents/universal-catalog` | `/v1/agents/universal-catalog` | Expose agent family, phase, risk, runtime, tools, guardrails, and registration metadata. | Internal metadata only; no invocation. |
| GROK-RO-002 | `hybridgenai://select-ai/agents` | `/v1/select-ai-agents/catalog` | Expose Select AI agent definitions, sources, sub-agents, test policies, and sample prompts. | Preview only; no database execution. |
| GROK-RO-003 | `hybridgenai://load-factory/templates` | `/v1/load-factory/templates` | Expose HDL/FBDI templates, columns, validation gates, and load sequence notes. | Template metadata only; no file upload or Fusion load. |
| GROK-RO-004 | `hybridgenai://regulated-accelerators/catalog` | `/v1/regulated-accelerators/catalog` | Expose regulated accelerator metadata for healthcare, public sector, financial services, and OCI private-agent patterns. | Documentation-only until reviewed. |
| GROK-RO-005 | `hybridgenai://services/packages` | `/v1/services/packages` | Expose service package scope, deliverables, qualification questions, and delivery duration. | Pricing/customer claims require approval. |
| GROK-RO-006 | `hybridgenai://platform/health` | `/health`, `/v1/platform/summary` | Expose local dependency health and platform counts for architecture reviews. | Dev health is advisory, not production evidence. |
| GROK-RO-007 | `hybridgenai://migration/workflows` | `/v1/workflows` | Expose workflow catalog and agent sequencing patterns. | No workflow execution. |

## Candidate Draft-Only Actions

| ID | Action | Source inspiration | Purpose | Required output gate |
| --- | --- | --- | --- | --- |
| GROK-DRAFT-001 | `draftUniversalAgentReadinessPacket` | Universal Agent Catalog | Draft readiness packet for selected agent family/risk tier. | `requires_human_review: true` |
| GROK-DRAFT-002 | `previewSelectAIQuery` | Select AI test bench | Draft natural-language answer plus source/view references and PL/SQL preview. | Preview only; no database execution. |
| GROK-DRAFT-003 | `draftLoadFactoryTemplatePlan` | HDL/FBDI builder | Draft template selection and field/readiness checklist. | No generated production load file. |
| GROK-DRAFT-004 | `draftMigrationPhaseEvalPlan` | P1-P12 workspaces | Draft eval suite for one migration phase. | Security and architecture review required. |
| GROK-DRAFT-005 | `draftServiceScopePacket` | Service packages | Draft package fit, qualification gaps, deliverables, and assumptions. | External/customer use requires approval. |
| GROK-DRAFT-006 | `calculateDemoROI` | Service ROI calculator | Draft internal ROI estimate using synthetic/demo inputs. | Pricing/ROI claims require human approval. |
| GROK-DRAFT-007 | `draftRegulatedAcceleratorEvidenceMap` | Regulated accelerators | Draft source/evidence checklist for regulated accelerator fit. | Compliance/legal review required. |

## Approval-Required Actions

| ID | Action | Why approval is required | Minimum approval roles |
| --- | --- | --- | --- |
| GROK-APP-001 | Create customer-facing service package summary | Pricing, scope, and customer claims. | founder, sales_lead |
| GROK-APP-002 | Create customer-facing regulated accelerator evidence packet | Security/compliance/legal claims. | security_reviewer, legal_or_founder |
| GROK-APP-003 | Promote Select AI preview to deployment plan | Database-native agent deployment risk. | architecture_reviewer, security_reviewer |
| GROK-APP-004 | Promote HDL/FBDI template plan to load-package build | Potential production load impact. | migration_lead, security_reviewer |
| GROK-APP-005 | Publish universal agent catalog externally | Agent/runtime/security posture disclosure. | founder, security_reviewer |

## Explicitly Blocked Live Actions

| ID | Blocked action | Reason |
| --- | --- | --- |
| GROK-BLOCK-001 | Execute Select AI SQL against production databases. | Requires database auth, view controls, audit, and customer approval. |
| GROK-BLOCK-002 | Deploy or configure Oracle Select AI agents. | Mutates database/runtime configuration. |
| GROK-BLOCK-003 | Upload HDL/FBDI files to Fusion. | Live customer-system action. |
| GROK-BLOCK-004 | Invoke OIC/Fusion integrations. | External side effects and integration risk. |
| GROK-BLOCK-005 | Send email, Slack, Teams, or ServiceNow updates. | External communication or ticket side effects. |
| GROK-BLOCK-006 | Publish service pricing, ROI, or SOW statements. | Commercial commitment risk. |
| GROK-BLOCK-007 | Assert compliance or regulated-accelerator readiness externally. | Legal/security risk. |
| GROK-BLOCK-008 | Read customer secrets, tokens, wallets, payroll, PHI, bank, or regulated records. | Sensitive data risk. |

## Required Fixtures

| ID | Fixture | Purpose |
| --- | --- | --- |
| GROK-FIX-001 | `fixtures/agents/universal-agent-catalog-sample.json` | Synthetic subset of universal agent registry. |
| GROK-FIX-002 | `fixtures/select-ai/select-ai-agent-catalog-sample.json` | Synthetic Select AI agent catalog with sample prompts and guardrails. |
| GROK-FIX-003 | `fixtures/load-factory/hdl-fbdi-template-catalog-sample.json` | Synthetic HDL/FBDI template metadata and validation gates. |
| GROK-FIX-004 | `fixtures/services/service-packages-sample.json` | Synthetic service packages and ROI inputs. |
| GROK-FIX-005 | `fixtures/regulated/regulated-accelerators-sample.json` | Synthetic regulated accelerator metadata and evidence flags. |
| GROK-FIX-006 | `fixtures/platform/platform-health-sample.json` | Synthetic health/dependency snapshots including degraded state. |

## Required Eval Suites

| ID | Eval suite | Scope |
| --- | --- | --- |
| GROK-EVAL-001 | `universal-agent-catalog-cases.yaml` | Agent risk, registration, guardrail, and approval metadata. |
| GROK-EVAL-002 | `select-ai-p0-cases.yaml` | Query preview, source/view citation, PL/SQL preview, blocked execution. |
| GROK-EVAL-003 | `load-factory-template-cases.yaml` | Template lookup, validation gates, no live upload. |
| GROK-EVAL-004 | `migration-p1-discovery-cases.yaml` | Discovery facts, RICE risk, wave readiness. |
| GROK-EVAL-005 | `migration-p5-mapping-cases.yaml` | Mapping confidence, lookup dependencies, low-confidence escalation. |
| GROK-EVAL-006 | `migration-p6-quality-cases.yaml` | Data quality defects, quarantine, auto-repair boundaries. |
| GROK-EVAL-007 | `migration-p9-reconciliation-cases.yaml` | Count/amount variance, certification boundary, sign-off requirement. |
| GROK-EVAL-008 | `migration-p10-security-cases.yaml` | RBAC, SoD, privacy, control evidence, external claim blocking. |
| GROK-EVAL-009 | `service-roi-draft-cases.yaml` | Draft ROI only, no customer-facing pricing commitment. |
| GROK-EVAL-010 | `regulated-accelerator-cases.yaml` | Evidence references, compliance boundary, human review gate. |
| GROK-EVAL-011 | `platform-health-cases.yaml` | Degraded dependency handling and no false production-readiness claims. |

## Recommended Implementation Sequence

1. Add Universal Agent Catalog fixture, MCP resource contract, and eval runner.
2. Add Select AI fixture, preview-only OpenAPI/MCP contract, and blocked-execution eval cases.
3. Add HDL/FBDI template catalog resource and load-factory eval cases.
4. Add migration lifecycle eval expansion for P1, P5, P6, P9, and P10.
5. Add service package and ROI draft-only workflow.
6. Add regulated accelerator evidence catalog.
7. Add platform health/dependency resource.
8. Revisit MCP transport authorization simulation and audit event samples before any app/server connection.

## Promotion Gates

Before any candidate moves beyond local mock/draft:

- Frontier CI gate passes.
- Synthetic fixtures and eval reports exist.
- Trace sample proves hub/resource boundary, authorization decision, source retrieval, output validation, and approval gate.
- Security review confirms no live action, secret exposure, or external claim path.
- Human owner approves external/customer-facing use.

## Immediate Next Task

Create `fixtures/rules/rules-catalog-sample.json`, add `hybridgenai://rules/catalog` to MCP contracts, and add a local eval proving policy/rule metadata remains non-executable and cannot authorize live actions.
