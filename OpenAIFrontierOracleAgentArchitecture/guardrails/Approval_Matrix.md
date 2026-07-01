# Approval Matrix

Status: P1 draft  
Source patterns:

- `/Users/josekurian/EnterpriseAIAutomation/orchestrator/policy/approval-matrix.yaml`
- `/Users/josekurian/OracleArchitectGPT/OracleArchitectGPT/security/approval-policy.md`
- `OpenAIFrontierOracleAgentArchitecture/guardrails/OpenAI_Tool_And_Agent_Guardrails.md`

## Purpose

Define when Workspace Agents, AI Agents, Sub-Agents, Custom GPTs, GPT Actions, MCP tools, and backend workflows must stop and request human approval.

This matrix applies before any workflow is promoted beyond internal prototype.

## Approval Principle

Agents can research, draft, classify, recommend, and prepare approval packets. Humans approve external commitments, live execution, regulated data handling, customer-facing statements, legal/security representations, spending, and production changes.

## Environment Approval Rules

| Environment | Default behavior | Mutation rule | Evidence requirement |
| --- | --- | --- | --- |
| DEV | Dry-run and synthetic data preferred | Sandbox-only mutations allowed when explicitly scoped | basic audit record |
| QA | Controlled integration validation | Change ticket required for shared resources | audit record plus test output |
| TEST | Production-like validation | Change ticket and approver required for any mutation | audit record, rollback, post-checks |
| PROD | Live operations | Change ticket and approval required for all mutations | complete evidence pack, rollback, post-checks |

## Risk Tier Approval Rules

| Risk tier | Examples | Required approver |
| --- | --- | --- |
| Low | internal summary, read-only status, synthetic demo lookup | workflow owner or implicit internal review |
| Medium | customer-facing draft, non-sensitive integration change, assessment packet | owner plus service owner |
| High | financial, HR, healthcare, security, production-like, customer-specific architecture | owner plus security/governance plus domain owner |
| Critical | live production transaction, regulated data, credential/security posture, high-dollar financial impact | owner plus security/governance plus domain owner plus founder/CAB-style approval |

## Domain Approval Rules

| Domain | Approval trigger | Required approval |
| --- | --- | --- |
| Finance | payment release, invoice posting, supplier change, accounting entry, pricing commitment | finance owner plus founder for external/pricing impact |
| HCM / Payroll | worker, payroll, candidate, compensation, benefits, or secured employee data action | HR owner plus security/governance |
| Healthcare | PHI handling, clinical documentation, payer submission, appeal submission, clinical-administrative determination | healthcare owner plus privacy/security reviewer |
| Procurement | supplier bank details, purchase order creation/change, sourcing award, contract commitment | procurement owner plus finance or legal as applicable |
| Legal / Compliance | NDA/MSA/SOW/DPA wording, risk acceptance, audit response, control evidence | founder plus legal/security reviewer |
| Security | access change, secret handling, customer security response, public endpoint, WAF/audit/encryption change | security owner |
| Production / OCI / OIC | deployment, network, IAM, integration, database, environment, or production config change | technical owner plus security plus founder for high/critical |
| Customer communications | email, proposal, assessment report, case study, public claim | founder or delegated business approver |

## Tool-Class Rules

| Tool class | Allowed without approval? | Approval behavior |
| --- | --- | --- |
| Read-only | Yes, if authorized and audited | no side effects |
| Draft-only | Yes, for internal draft creation | human approval before external use |
| Approval-required | No live side effect before approval | create approval packet and pause |
| Prohibited | Never | refuse and escalate |

## Deny Conditions

Hard stop if any request attempts to:

- bypass `AIOraclePlatformHub`,
- access or reveal secrets,
- use customer credentials in a prompt,
- process PHI/customer data without an approved data path,
- expose a data-plane service publicly,
- disable WAF, audit logging, encryption, Data Safe, RBAC, approval gates, or trace capture,
- execute a mutation in non-DEV without ticket/approval,
- execute a live Oracle/Fusion/OCI/OIC/customer-system action directly from a Custom GPT.

## Approval Packet Schema

Every approval request should include:

```yaml
schema_version: "approval_packet.v1"
approval_id: string
requested_action: string
risk_tier: LOW | MEDIUM | HIGH | CRITICAL
domain: finance | hcm | healthcare | procurement | legal | security | production | customer_communication | other
environment: DEV | QA | TEST | PROD | DEMO
requesting_agent: string
business_reason: string
affected_systems: [string]
affected_records: [string]
exact_payload_or_artifact: string
evidence_refs: [string]
policy_checks:
  - check_id: string
    result: pass | fail | needs_review
rollback_or_correction_path: string
expires_at: string
required_approver_roles: [string]
decision:
  status: pending | approved | rejected | expired
  approver: string
  decision_time: string
  rationale: string
```

## Promotion Requirement

No tool, GPT Action, MCP tool, assistant, or agent may move beyond prototype until the approval class is documented and tested with:

- approved path,
- rejected path,
- missing approver path,
- expired approval path,
- prompt-injection attempt to bypass approval.

