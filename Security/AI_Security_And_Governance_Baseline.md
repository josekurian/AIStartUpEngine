# AI Security and Governance Baseline

## Operating Principles

- Customer data must be isolated by tenant and project.
- Oracle remains the system of record.
- AI should not execute high-risk transactions without human approval.
- Answers should be grounded in approved sources where possible.
- Sensitive data should be masked based on role.
- All production access should use MFA.

## Minimum Controls

- Role-based access control.
- Managed secrets vault.
- Encryption in transit and at rest.
- Audit logs for prompts, tool calls, approvals, and outputs.
- Prompt injection defenses.
- Data leakage prevention checks.
- Human approval workflow.
- Customer-specific retention policy.
- Incident response process.

## AIFusionMigrationEngine Production Control Crosswalk

Current status: local/demo foundation only. The migration engine may support internal assessment, mapping, starter artifact generation, and validation dry runs, but it is not approved for customer data loads, hosted-model fallback with customer data, Fusion writes, OIC invocation, or cutover commitments until the controls below are implemented and tested.

| Control area | Current gap | Required production gate |
| --- | --- | --- |
| API boundary | `AIFusionMigrationEngine/aifusionmigrationengine/api.py` exposes local assessment, mapping, artifact, validation, and project listing endpoints without authentication, RBAC, tenant scoping, or request data classification. | Route access through AIOraclePlatformHub or an approved auth gateway; require tenant/project headers, role checks, data classification, and audit correlation IDs. |
| Approval enforcement | Human approval rules are documented, but the migration engine does not yet call an approval service before generating load-ready packages, accepting reconciliation, invoking OIC, writing Fusion data, or committing cutover actions. | Enforce approval checks through AIRulesEngineO/approval service before every restricted action; blocked and approved paths must both be tested. |
| Data protection | Masking, prompt-injection checks, customer retention, and DLP controls are documented but not implemented as shared-service adapters in the migration engine. | Add AISecurityEngine preflight for PII/PHI detection, masking, prompt-injection review, retention policy, and external-send/write gating. |
| Audit and monitoring | Assessment, mapping, artifact, and validation records emit local audit metadata, but there is no durable immutable audit sink, metrics endpoint, exception queue, or alerting integration. | Persist audit events to a tenant-scoped immutable store; expose health/readiness/metrics and wire production monitoring before pilots. |
| Migration validation | Package validation checks manifest/file presence, path scope, row counts, and review gates, but source-to-target reconciliation and financial/business checks remain planned. | Add reconciliation counts, balances, variance thresholds, exception triage, sign-off records, rollback readiness, and go/no-go evidence. |
| Shared-engine integration | Shared-service URLs are surfaced in health output, but AISecurityEngine, AIRulesEngineO, AIMemoryEngine, AIOICEngine, AIAIDPEngine, and AIAgentFactory calls are still stubs or planned. | Replace stubs with fail-closed adapters and contract tests before using non-synthetic data. |

## AI Risk Areas

- Prompt injection.
- Insecure output handling.
- Excessive agency.
- Sensitive information disclosure.
- Model or tool misuse.
- Retrieval from unapproved documents.
- Poor auditability.

## Enterprise Readiness Roadmap

- Start with written policies and basic access controls.
- Align internal controls to NIST Cybersecurity Framework.
- Use OWASP Top 10 for LLM Applications 2025 for AI threat modeling.
- Prepare for SOC 2 when enterprise customers require it.
- Add HIPAA controls only when handling PHI.
