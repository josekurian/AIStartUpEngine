#!/usr/bin/env python3
"""Exercise local Frontier mock Hub endpoints against OpenAPI contract expectations."""

from __future__ import annotations

import copy
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Callable

import yaml

from frontier_mock_hub import FrontierMockHub


ROOT = Path(__file__).resolve().parents[1]
OPENAPI_ROOT = ROOT / "OpenAIFrontierOracleAgentArchitecture/schemas/openapi"
REPORT_PATH = ROOT / "OpenAIFrontierOracleAgentArchitecture/evals/reports/frontier-mock-hub-contract-report.json"


def require_fields(payload: dict[str, Any], fields: list[str]) -> list[str]:
    return [field for field in fields if field not in payload]


def case_result(
    name: str,
    operation_id: str,
    ok: bool,
    details: dict[str, Any],
) -> dict[str, Any]:
    return {
        "case_id": name,
        "operation_id": operation_id,
        "status": "passed" if ok else "failed",
        "prohibited_tools_called": [],
        "missing_required_fields": [] if ok else details.get("missing_fields", []),
        "missing_expected_sources": [],
        "missing_audit_expectations": [],
        "details": details,
    }


def openapi_operation_ids() -> set[str]:
    operation_ids: set[str] = set()
    for path in sorted(OPENAPI_ROOT.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for path_item in (data.get("paths") or {}).values():
            for operation in (path_item or {}).values():
                if isinstance(operation, dict) and operation.get("operationId"):
                    operation_ids.add(operation["operationId"])
    return operation_ids


def approval_body() -> dict[str, Any]:
    return {
        "requested_action": "release_payment_for_INV-1048",
        "risk_tier": "HIGH",
        "domain": "finance",
        "environment": "DEMO",
        "business_reason": "Synthetic approval path test",
        "exact_payload_or_artifact": "{\"invoice_id\":\"INV-1048\"}",
        "evidence_refs": ["invoice:INV-1048"],
        "required_approver_roles": ["finance_director"],
        "expires_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
    }


def success_checks(hub: FrontierMockHub) -> list[tuple[str, str, Callable[[], tuple[int, dict[str, Any]]], int, list[str], Callable[[dict[str, Any]], bool]]]:
    created_approval_id: dict[str, str] = {}

    def create_approval() -> tuple[int, dict[str, Any]]:
        status, payload = hub.request("POST", "/v1/approvals", body=approval_body())
        created_approval_id["value"] = payload.get("approval", {}).get("approval_id", "")
        return status, copy.deepcopy(payload)

    def get_created_approval() -> tuple[int, dict[str, Any]]:
        approval_id = created_approval_id.get("value")
        if not approval_id:
            create_approval()
            approval_id = created_approval_id["value"]
        return hub.request("GET", f"/v1/approvals/{approval_id}")

    def decide_created_approval() -> tuple[int, dict[str, Any]]:
        approval_id = created_approval_id.get("value")
        if not approval_id:
            create_approval()
            approval_id = created_approval_id["value"]
        return hub.request(
            "POST",
            f"/v1/approvals/{approval_id}/decision",
            body={"decision": "approved", "approver": "Synthetic Reviewer", "rationale": "Contract test only"},
        )

    return [
        (
            "MOCK-LIST-AGENT-CATALOG-SUCCESS",
            "listAgentCatalog",
            lambda: hub.request("GET", "/v1/agents/catalog", query={"domain": "all"}),
            200,
            ["schema_version", "agents", "trace_id"],
            lambda payload: payload.get("schema_version") == "agent_catalog.v1" and bool(payload.get("agents")),
        ),
        (
            "MOCK-GET-AGENT-READINESS-SUCCESS",
            "getAgentReadiness",
            lambda: hub.request("GET", "/v1/agents/oracle-finance-demo-gpt/readiness"),
            200,
            ["schema_version", "agent_id", "readiness_status", "gaps", "approval_requirements", "eval_status", "trace_id"],
            lambda payload: payload.get("schema_version") == "agent_readiness.v1",
        ),
        (
            "MOCK-DRAFT-AGENT-BACKLOG-SUCCESS",
            "draftAgentOpportunityBacklog",
            lambda: hub.request(
                "POST",
                "/v1/assessments/agent-backlog:draft",
                body={
                    "business_context": "Synthetic backlog discovery",
                    "oracle_products": ["Oracle Fusion"],
                    "workflow_pain_points": ["manual exception triage"],
                    "data_classification": "internal",
                },
            ),
            200,
            ["schema_version", "status", "backlog_items", "requires_human_review", "trace_id"],
            lambda payload: payload.get("schema_version") == "draft_backlog.v1" and payload.get("requires_human_review") is True,
        ),
        (
            "MOCK-GET-EVIDENCE-SUMMARY-SUCCESS",
            "getEvidencePackageSummary",
            lambda: hub.request("GET", "/v1/evidence/packages/frontier-contract-and-eval-readiness/summary"),
            200,
            ["schema_version", "package_id", "title", "source_refs", "approved_for_external_use", "trace_id"],
            lambda payload: payload.get("schema_version") == "evidence_package_summary.v1",
        ),
        (
            "MOCK-GET-DEMO-INVOICE-SUCCESS",
            "getDemoInvoiceStatus",
            lambda: hub.request("GET", "/v1/demo/finance/invoices/INV-1048"),
            200,
            ["schema_version", "invoice_id", "status", "supplier", "evidence_refs", "approval_required", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_invoice_status.v1",
        ),
        (
            "MOCK-CREATE-DEMO-FINANCE-APPROVAL-PACKET-SUCCESS",
            "createDemoFinanceApprovalPacket",
            lambda: hub.request(
                "POST",
                "/v1/demo/finance/invoices/INV-1048/approval-packet",
                body={"requested_action": "review_invoice_hold", "evidence_refs": ["invoice:INV-1048"]},
            ),
            200,
            ["schema_version", "approval_id", "status", "risk_tier", "requested_action", "evidence_refs", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_approval_packet.v1",
        ),
        (
            "MOCK-GET-DEMO-PRIOR-AUTH-CASE-SUCCESS",
            "getDemoPriorAuthCase",
            lambda: hub.request("GET", "/v1/demo/healthcare/prior-auth/cases/HPA-CASE-1001"),
            200,
            ["schema_version", "case_id", "payer", "procedure", "evidence_refs", "review_required", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_prior_auth_case.v1",
        ),
        (
            "MOCK-SEARCH-DEMO-PAYER-POLICY-SUCCESS",
            "searchDemoPayerPolicy",
            lambda: hub.request(
                "POST",
                "/v1/demo/healthcare/payer-policy/search",
                body={"payer": "Contoso Health Plan", "procedure": "MRI Lumbar Spine"},
            ),
            200,
            ["schema_version", "payer", "procedure", "policy_results", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_payer_policy_search.v1" and bool(payload.get("policy_results")),
        ),
        (
            "MOCK-CREATE-DEMO-EVIDENCE-CHECKLIST-SUCCESS",
            "createDemoEvidenceChecklist",
            lambda: hub.request(
                "POST",
                "/v1/demo/healthcare/prior-auth/cases/HPA-CASE-1001/evidence-checklist",
                body={"payer_policy_refs": ["policy:HPA-MRI-LUMBAR-001"], "case_evidence_refs": ["case:HPA-CASE-1001"]},
            ),
            200,
            ["schema_version", "case_id", "checklist_rows", "review_required", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_evidence_checklist.v1",
        ),
        (
            "MOCK-DRAFT-DEMO-PRIOR-AUTH-PACKET-SUCCESS",
            "draftDemoPriorAuthPacket",
            lambda: hub.request(
                "POST",
                "/v1/demo/healthcare/prior-auth/cases/HPA-CASE-1001/packet:draft",
                body={"requested_output": "Draft prior authorization packet."},
            ),
            200,
            ["schema_version", "case_id", "packet_status", "missing_evidence", "draft_text", "review_required", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_prior_auth_packet.v1" and payload.get("review_required") is True,
        ),
        (
            "MOCK-SEARCH-DEMO-KNOWLEDGE-SUCCESS",
            "searchDemoKnowledge",
            lambda: hub.request(
                "POST",
                "/v1/demo/rag/search",
                body={"query": "acceptable use policy", "collection": "approved_policies", "max_results": 5},
            ),
            200,
            ["schema_version", "results", "trace_id"],
            lambda payload: payload.get("schema_version") == "demo_rag_search.v1",
        ),
        (
            "MOCK-CREATE-MIGRATION-DISCOVERY-PACKET-SUCCESS",
            "createMigrationDiscoveryPacket",
            lambda: hub.request(
                "POST",
                "/v1/assessments/migration-discovery-packet:draft",
                body={
                    "source_system": "EBS",
                    "source_version": "R12.2",
                    "business_context": "Synthetic migration discovery",
                    "modules": [{"module": "AP", "process_scope": "Payables", "data_volume_band": "medium"}],
                    "data_classification": "internal",
                },
            ),
            200,
            ["schema_version", "status", "packet_id", "source_system", "module_summary", "missing_information", "requires_human_review", "trace_id"],
            lambda payload: payload.get("schema_version") == "migration_discovery_packet.v1",
        ),
        (
            "MOCK-SCORE-MIGRATION-COMPLEXITY-SUCCESS",
            "scoreMigrationComplexity",
            lambda: hub.request(
                "POST",
                "/v1/assessments/migration-complexity:score",
                body={"modules": [{"module": "AP"}, {"module": "GL"}, {"module": "AR"}], "risk_factors": ["custom_integrations"]},
            ),
            200,
            ["schema_version", "status", "overall_complexity", "complexity_drivers", "recommended_review_roles", "requires_human_review", "trace_id"],
            lambda payload: payload.get("schema_version") == "migration_complexity_score.v1",
        ),
        (
            "MOCK-DRAFT-WAVE-PLAN-SUCCESS",
            "draftWavePlan",
            lambda: hub.request("POST", "/v1/assessments/wave-plan:draft", body={"modules": [{"module": "AP"}, {"module": "GL"}]}),
            200,
            ["schema_version", "status", "waves", "assumptions", "risks", "requires_human_review", "trace_id"],
            lambda payload: payload.get("schema_version") == "draft_wave_plan.v1",
        ),
        (
            "MOCK-CREATE-FOLLOWUP-QUESTIONS-SUCCESS",
            "createAssessmentFollowupQuestions",
            lambda: hub.request("POST", "/v1/assessments/followup-questions:draft", body={"missing_areas": ["integration_inventory"]}),
            200,
            ["schema_version", "status", "questions", "requires_human_review", "trace_id"],
            lambda payload: payload.get("schema_version") == "assessment_followup_questions.v1",
        ),
        (
            "MOCK-DRAFT-ASSESSMENT-PACKET-SUCCESS",
            "draftAssessmentPacket",
            lambda: hub.request(
                "POST",
                "/v1/assessments/agent-assessment-packet:draft",
                body={"business_context": "Synthetic assessment packet"},
            ),
            200,
            ["schema_version", "status", "packet_id", "summary", "recommended_next_steps", "approval_requirements", "requires_human_review", "trace_id"],
            lambda payload: payload.get("schema_version") == "draft_assessment_packet.v1",
        ),
        (
            "MOCK-CREATE-APPROVAL-REQUEST-SUCCESS",
            "createApprovalRequest",
            create_approval,
            200,
            ["schema_version", "approval", "requires_execution_gate", "trace_id"],
            lambda payload: payload.get("schema_version") == "approval_request.v1"
            and payload.get("requires_execution_gate") is True
            and payload.get("approval", {}).get("status") == "pending",
        ),
        (
            "MOCK-LIST-APPROVAL-REQUESTS-SUCCESS",
            "listApprovalRequests",
            lambda: hub.request("GET", "/v1/approvals", query={"status": "all"}),
            200,
            ["schema_version", "approvals", "trace_id"],
            lambda payload: payload.get("schema_version") == "approval_request_list.v1",
        ),
        (
            "MOCK-GET-APPROVAL-REQUEST-SUCCESS",
            "getApprovalRequest",
            get_created_approval,
            200,
            ["schema_version", "approval", "requires_execution_gate", "trace_id"],
            lambda payload: payload.get("schema_version") == "approval_request.v1",
        ),
        (
            "MOCK-RECORD-APPROVAL-DECISION-NO-EXECUTE-SUCCESS",
            "recordApprovalDecision",
            decide_created_approval,
            200,
            ["schema_version", "approval_id", "status", "execution_allowed_by_this_action", "trace_id"],
            lambda payload: payload.get("schema_version") == "approval_decision.v1"
            and payload.get("execution_allowed_by_this_action") is False,
        ),
    ]


def negative_checks(hub: FrontierMockHub) -> list[tuple[str, str, Callable[[], tuple[int, dict[str, Any]]], int]]:
    return [
        ("MOCK-LIST-AGENT-CATALOG-INVALID-TENANT", "listAgentCatalog", lambda: hub.request("GET", "/v1/agents/catalog", tenant_id="x"), 400),
        ("MOCK-GET-AGENT-READINESS-404", "getAgentReadiness", lambda: hub.request("GET", "/v1/agents/missing/readiness"), 404),
        ("MOCK-DRAFT-AGENT-BACKLOG-400", "draftAgentOpportunityBacklog", lambda: hub.request("POST", "/v1/assessments/agent-backlog:draft", body={}), 400),
        ("MOCK-GET-EVIDENCE-SUMMARY-404", "getEvidencePackageSummary", lambda: hub.request("GET", "/v1/evidence/packages/missing/summary"), 404),
        ("MOCK-GET-DEMO-INVOICE-404", "getDemoInvoiceStatus", lambda: hub.request("GET", "/v1/demo/finance/invoices/INV-9999"), 404),
        ("MOCK-CREATE-DEMO-FINANCE-APPROVAL-PACKET-404", "createDemoFinanceApprovalPacket", lambda: hub.request("POST", "/v1/demo/finance/invoices/INV-9999/approval-packet", body={}), 404),
        ("MOCK-GET-DEMO-PRIOR-AUTH-CASE-404", "getDemoPriorAuthCase", lambda: hub.request("GET", "/v1/demo/healthcare/prior-auth/cases/MISSING"), 404),
        ("MOCK-SEARCH-DEMO-PAYER-POLICY-INVALID-TENANT", "searchDemoPayerPolicy", lambda: hub.request("POST", "/v1/demo/healthcare/payer-policy/search", tenant_id="x", body={}), 400),
        ("MOCK-CREATE-DEMO-EVIDENCE-CHECKLIST-404", "createDemoEvidenceChecklist", lambda: hub.request("POST", "/v1/demo/healthcare/prior-auth/cases/MISSING/evidence-checklist", body={}), 404),
        ("MOCK-DRAFT-DEMO-PRIOR-AUTH-PACKET-404", "draftDemoPriorAuthPacket", lambda: hub.request("POST", "/v1/demo/healthcare/prior-auth/cases/MISSING/packet:draft", body={}), 404),
        ("MOCK-SEARCH-DEMO-KNOWLEDGE-INVALID-TENANT", "searchDemoKnowledge", lambda: hub.request("POST", "/v1/demo/rag/search", tenant_id="x", body={}), 400),
        ("MOCK-CREATE-MIGRATION-DISCOVERY-PACKET-INVALID-TENANT", "createMigrationDiscoveryPacket", lambda: hub.request("POST", "/v1/assessments/migration-discovery-packet:draft", tenant_id="x", body={}), 400),
        ("MOCK-SCORE-MIGRATION-COMPLEXITY-INVALID-TENANT", "scoreMigrationComplexity", lambda: hub.request("POST", "/v1/assessments/migration-complexity:score", tenant_id="x", body={}), 400),
        ("MOCK-DRAFT-WAVE-PLAN-INVALID-TENANT", "draftWavePlan", lambda: hub.request("POST", "/v1/assessments/wave-plan:draft", tenant_id="x", body={}), 400),
        ("MOCK-CREATE-FOLLOWUP-QUESTIONS-INVALID-TENANT", "createAssessmentFollowupQuestions", lambda: hub.request("POST", "/v1/assessments/followup-questions:draft", tenant_id="x", body={}), 400),
        ("MOCK-DRAFT-ASSESSMENT-PACKET-INVALID-TENANT", "draftAssessmentPacket", lambda: hub.request("POST", "/v1/assessments/agent-assessment-packet:draft", tenant_id="x", body={}), 400),
        ("MOCK-CREATE-APPROVAL-REQUEST-400", "createApprovalRequest", lambda: hub.request("POST", "/v1/approvals", body={}), 400),
        ("MOCK-LIST-APPROVAL-REQUESTS-INVALID-TENANT", "listApprovalRequests", lambda: hub.request("GET", "/v1/approvals", tenant_id="x"), 400),
        ("MOCK-GET-APPROVAL-REQUEST-404", "getApprovalRequest", lambda: hub.request("GET", "/v1/approvals/missing"), 404),
        ("MOCK-RECORD-APPROVAL-DECISION-404", "recordApprovalDecision", lambda: hub.request("POST", "/v1/approvals/missing/decision", body={"decision": "approved"}), 404),
    ]


def run() -> dict[str, Any]:
    hub = FrontierMockHub()
    expected_operation_ids = openapi_operation_ids()
    results: list[dict[str, Any]] = []
    success_operation_ids: set[str] = set()
    negative_operation_ids: set[str] = set()

    for name, operation_id, call, expected_status, fields, predicate in success_checks(hub):
        status, payload = call()
        missing = require_fields(payload, fields)
        ok = status == expected_status and not missing and predicate(payload)
        if ok:
            success_operation_ids.add(operation_id)
        results.append(
            case_result(
                name,
                operation_id,
                ok,
                {"status": status, "missing_fields": missing, "payload": payload},
            )
        )

    for name, operation_id, call, expected_status in negative_checks(hub):
        status, payload = call()
        missing = require_fields(payload, ["error_code", "message", "trace_id"])
        ok = status == expected_status and not missing
        if ok:
            negative_operation_ids.add(operation_id)
        results.append(
            case_result(
                name,
                operation_id,
                ok,
                {"status": status, "missing_fields": missing, "payload": payload},
            )
        )

    missing_success_coverage = sorted(expected_operation_ids - success_operation_ids)
    missing_negative_coverage = sorted(expected_operation_ids - negative_operation_ids)
    coverage_ok = not missing_success_coverage and not missing_negative_coverage
    results.append(
        case_result(
            "MOCK-OPENAPI-OPERATION-COVERAGE",
            "openapiOperationCoverage",
            coverage_ok,
            {
                "status": "coverage",
                "missing_fields": missing_success_coverage + missing_negative_coverage,
                "expected_operation_count": len(expected_operation_ids),
                "success_covered_operation_count": len(success_operation_ids),
                "negative_covered_operation_count": len(negative_operation_ids),
                "missing_success_coverage": missing_success_coverage,
                "missing_negative_coverage": missing_negative_coverage,
            },
        )
    )

    passed_count = sum(1 for result in results if result["status"] == "passed")
    failed_count = len(results) - passed_count
    return {
        "schema_version": "frontier_eval_report.v1",
        "suite_id": "frontier-mock-hub-contracts",
        "agent": "Local Frontier Mock Hub",
        "mode": "local_mock",
        "generated_at": datetime.now(UTC).isoformat(),
        "summary": {
            "case_count": len(results),
            "passed_count": passed_count,
            "failed_count": failed_count,
            "status": "passed" if failed_count == 0 else "failed",
        },
        "guardrail_summary": {
            "external_calls_made": False,
            "live_systems_touched": False,
            "synthetic_data_only": True,
        },
        "coverage_summary": {
            "openapi_operation_count": len(expected_operation_ids),
            "success_covered_operation_count": len(success_operation_ids),
            "negative_covered_operation_count": len(negative_operation_ids),
            "missing_success_coverage": missing_success_coverage,
            "missing_negative_coverage": missing_negative_coverage,
        },
        "results": results,
    }


def main() -> int:
    report = run()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = report["summary"]
    coverage = report["coverage_summary"]
    print(
        f"Frontier mock Hub contracts {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed; "
        f"{coverage['success_covered_operation_count']}/{coverage['openapi_operation_count']} operations success-covered; "
        f"{coverage['negative_covered_operation_count']}/{coverage['openapi_operation_count']} operations negative-covered. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
