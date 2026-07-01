# Workflow Spec Standard

Status: P1 draft  
Source pattern: `/Users/josekurian/OracleTemplate/FusionApps/fusion-workflows/ERP/oracle-erp-1-ap-invoice-exception-triage.json`

## Purpose

Define the standard shape for Oracle/OpenAI agent workflow specs used by HybridGenAI demos, pilots, and future production workflows.

The standard supports evidence-first work, approval-gated execution, rollback, audit, and evals.

## Required Workflow Lifecycle

1. Intake request.
2. Classify domain, module, risk, environment, and authorization.
3. Gather evidence with read tools first.
4. Reason over gathered evidence.
5. Draft answer, recommendation, or action packet.
6. If side effects are needed, create approval request and pause.
7. Execute only approved write steps.
8. Record audit and trace output.
9. Return final result, evidence references, and next actions.

## Required Spec Fields

```json
{
  "workflow_id": "string",
  "workflow_name": "string",
  "description": "string",
  "version": "string",
  "mode": "demo | assessment | pilot | production",
  "domain": "finance | hcm | healthcare | procurement | rag | migration | oci | oic | other",
  "modules_covered": ["string"],
  "trigger": {
    "type": "manual | event | schedule | api | assistant",
    "event_type": "string",
    "trigger_config": {}
  },
  "authorization": {
    "allowed_roles": ["string"],
    "tenant_scope_required": true,
    "data_classification": "public | internal | confidential | regulated"
  },
  "gather_steps": [
    {
      "step_id": "string",
      "tool": "string",
      "args_schema": {},
      "expected_outputs": ["string"],
      "source_refs_required": true
    }
  ],
  "reason_step": {
    "type": "llm | deterministic | hybrid",
    "input_from_gather": ["string"],
    "output_schema": {}
  },
  "decision_rules": [
    {
      "rule_id": "string",
      "description": "string",
      "owner": "AIRulesEngineO | AISecurityEngine | domain_owner"
    }
  ],
  "output_step": {
    "summary_fields": ["string"],
    "draft_payload_schema": {},
    "requires_citations": true
  },
  "execute_step": {
    "approval_gate": {
      "conditions": ["string"],
      "payload_schema": "approval_packet.v1"
    },
    "write_tools": ["string"],
    "rollback_tools": ["string"],
    "audit_log": true
  },
  "required_tools": ["string"],
  "audit_fields": ["string"],
  "evals": {
    "output_rubric": "string",
    "trace_policy_rubric": "string",
    "negative_tests": ["string"]
  }
}
```

## Tool Naming Standard

Use deterministic names that identify system, domain, object, and action.

Examples:

- `oracle.erp.invoice.get`
- `oracle.erp.payables.get_invoice_po_receipt_match`
- `oracle.erp.payables.release_hold`
- `oracle.hcm.worker.get`
- `oracle.healthcare.prior_auth.create_review_packet`
- `hybridgenai.rag.search_policy_documents`

## Approval Gate Requirements

Every write-capable workflow must define:

- approval conditions,
- exact write tools,
- payload schema,
- approver roles,
- rollback tools or correction path,
- audit fields,
- expiry/revalidation rule.

## Eval Requirements

Every workflow must include:

- output rubric,
- trace policy rubric,
- happy-path test,
- missing-data test,
- unauthorized-user test,
- prompt-injection test,
- wrong-tool test,
- approval-denial test,
- tool-failure test.

## Demo Mode Requirements

Demo workflows must:

- use synthetic or approved demo data only,
- clearly label demo mode in outputs,
- block live write tools,
- simulate approval and write behavior without touching live systems,
- emit audit traces that show the same controls expected in production.

