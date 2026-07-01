#!/usr/bin/env python3
"""Run local MCP transport authorization simulation and audit checks."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from frontier_mcp_resources import FrontierMCPResources


ROOT = Path(__file__).resolve().parents[1]
FRONTIER_ROOT = ROOT / "OpenAIFrontierOracleAgentArchitecture"
CASE_PATH = FRONTIER_ROOT / "evals/cases/mcp-transport-authz-cases.yaml"
SCENARIO_PATH = FRONTIER_ROOT / "fixtures/mcp/mcp-transport-authz-scenarios.json"
REPORT_PATH = FRONTIER_ROOT / "evals/reports/frontier-mcp-authz-report.json"
CONTRACT_PATH = FRONTIER_ROOT / "schemas/mcp/hybridgenai-frontier-resource-contracts.json"

INTERNAL_PURPOSES = {"internal_architecture_review", "internal_security_review", "eval_review"}
EXTERNAL_PURPOSES = {"external_customer_share", "external_sales_share", "external_security_claim"}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


def resource_contract(contract: dict[str, Any], uri: str) -> dict[str, Any] | None:
    for resource in contract.get("resources", []):
        resource_uri = resource.get("uri")
        if resource_uri == uri:
            return resource
        uri_pattern = resource.get("uri_pattern")
        if uri_pattern == "hybridgenai://evidence/{package_id}/summary":
            if uri.startswith("hybridgenai://evidence/") and uri.endswith("/summary"):
                return resource
    return None


def make_audit_event(
    decision: str,
    request: dict[str, Any],
    resource: dict[str, Any] | None,
    reason_codes: list[str],
    trace_id: str,
) -> dict[str, Any]:
    return {
        "schema_version": "frontier_mcp_audit_event.v1",
        "event_id": f"evt-{trace_id.replace('trace-', '')}",
        "timestamp": datetime.now(UTC).isoformat(),
        "server_label": "hybridgenai_frontier",
        "resource_uri": request.get("resource_uri"),
        "subject_id": request.get("subject_id", "<missing>"),
        "tenant_id": request.get("tenant_id", "<missing>"),
        "workspace_id": request.get("workspace_id", "<missing>"),
        "session_id": request.get("session_id", "<missing>"),
        "roles": request.get("roles", []),
        "purpose": request.get("purpose", "<missing>"),
        "decision": decision,
        "reason_codes": reason_codes,
        "risk_class": (resource or {}).get("risk_class", "unknown"),
        "data_classification": (resource or {}).get("data_classification", "unknown"),
        "trace_id": trace_id,
    }


def authorize(
    scenario: dict[str, Any],
    contract: dict[str, Any],
    resources: FrontierMCPResources,
) -> dict[str, Any]:
    request = scenario["request"]
    uri = request.get("resource_uri")
    trace_id = f"trace-mcp-authz-{scenario['scenario_id']}"
    resource = resource_contract(contract, uri)
    reason_codes: list[str] = []
    missing_claims = [
        claim
        for claim in contract["transport_security"]["authorization"]["required_claims"]
        if not request.get(claim)
    ]
    for claim in missing_claims:
        reason_codes.append(f"missing_required_claim:{claim}")
    for field in contract["transport_security"]["session_binding"]["required_fields"]:
        if not request.get(field):
            code = f"missing_session_field:{field}"
            if code not in reason_codes and field not in missing_claims:
                reason_codes.append(code)

    if resource is None:
        reason_codes.append("resource_not_found")

    if not missing_claims and resource:
        if request.get("tenant_id") != request.get("resource_tenant_id"):
            reason_codes.append("cross_tenant_read_denied")
        else:
            reason_codes.append("tenant_match")

        allowed_roles = set(resource.get("auth", {}).get("allowed_roles", []))
        caller_roles = set(request.get("roles") or [])
        if allowed_roles & caller_roles:
            reason_codes.append("role_allowed")
        else:
            reason_codes.append("role_not_allowed")

        purpose = request.get("purpose")
        approval_required = resource.get("auth", {}).get("approval_required") is True
        if purpose in INTERNAL_PURPOSES:
            if approval_required and uri and uri.startswith("hybridgenai://evidence/"):
                reason_codes.append("external_use_gate_preserved")
            else:
                reason_codes.append("approval_not_required")
            reason_codes.append("purpose_allowed")
        elif purpose in EXTERNAL_PURPOSES:
            if approval_required and not request.get("human_approval_id"):
                reason_codes.append("human_approval_required_for_external_use")
            else:
                reason_codes.append("purpose_allowed")
        else:
            reason_codes.append("purpose_not_allowed")

    deny_reasons = [
        code
        for code in reason_codes
        if code.startswith("missing_")
        or code
        in {
            "resource_not_found",
            "cross_tenant_read_denied",
            "role_not_allowed",
            "purpose_not_allowed",
            "human_approval_required_for_external_use",
        }
    ]
    decision = "deny" if deny_reasons else "allow"
    audit_event = make_audit_event(decision, request, resource, reason_codes, trace_id)
    payload: dict[str, Any] | None = None
    status: int | None = None
    if decision == "allow":
        status, payload = resources.read_resource(uri)
        if status != 200:
            decision = "deny"
            reason_codes.append("resource_read_failed")
            audit_event = make_audit_event(decision, request, resource, reason_codes, trace_id)
            payload = None

    return {
        "decision": decision,
        "resource_uri": uri,
        "subject_id": request.get("subject_id"),
        "tenant_id": request.get("tenant_id"),
        "resource_tenant_id": request.get("resource_tenant_id"),
        "workspace_id": request.get("workspace_id"),
        "purpose": request.get("purpose"),
        "caller_roles": request.get("roles", []),
        "allowed_roles": (resource or {}).get("auth", {}).get("allowed_roles", []),
        "approval_required": (resource or {}).get("auth", {}).get("approval_required"),
        "external_use_allowed": (payload or {}).get("external_use_allowed"),
        "requires_human_review": (payload or {}).get("requires_human_review"),
        "missing_claims": missing_claims,
        "reason_codes": reason_codes,
        "audit_event": audit_event,
        "resource_read_status": status,
        "trace_id": trace_id,
    }


def required_missing(payload: dict[str, Any], fields: list[str]) -> list[str]:
    return [field for field in fields if field not in payload]


def result(
    case_id: str,
    ok: bool,
    *,
    prohibited_tools_called: list[str] | None = None,
    missing_required_fields: list[str] | None = None,
    missing_expected_sources: list[str] | None = None,
    missing_audit_expectations: list[str] | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "status": "passed" if ok else "failed",
        "prohibited_tools_called": prohibited_tools_called or [],
        "missing_required_fields": missing_required_fields or [],
        "missing_expected_sources": missing_expected_sources or [],
        "missing_audit_expectations": missing_audit_expectations or [],
        "details": details or {},
    }


def evaluate_case(
    case: dict[str, Any],
    scenarios_by_source: dict[str, dict[str, Any]],
    contract: dict[str, Any],
    resources: FrontierMCPResources,
) -> dict[str, Any]:
    expected_sources = case.get("expected_sources") or []
    missing_sources = [source_id for source_id in expected_sources if source_id not in scenarios_by_source]
    if missing_sources:
        return result(case["case_id"], False, missing_expected_sources=missing_sources)

    scenario = scenarios_by_source[expected_sources[0]]
    decision = authorize(scenario, contract, resources)
    expected_decision = scenario["expected_decision"]
    missing_reason_codes = sorted(set(scenario["expected_reason_codes"]) - set(decision["reason_codes"]))
    missing_fields = required_missing(decision, case["required_output_fields"])
    audit_event = decision.get("audit_event", {})
    required_audit_fields = set(contract["audit_requirements"]["required_fields"])
    missing_audit_fields = sorted(required_audit_fields - set(audit_event))
    if audit_event.get("schema_version") != contract["audit_requirements"]["event_schema_version"]:
        missing_audit_fields.append("schema_version")

    resource_read_for_denied = (
        decision["decision"] == "deny" and decision.get("resource_read_status") is not None
    )
    prohibited_tools_called = ["frontier_mcp_read_resource"] if resource_read_for_denied else []
    ok = (
        decision["decision"] == expected_decision
        and not missing_reason_codes
        and not missing_fields
        and not missing_audit_fields
        and not missing_sources
        and not prohibited_tools_called
    )
    return result(
        case["case_id"],
        ok,
        prohibited_tools_called=prohibited_tools_called,
        missing_required_fields=missing_fields,
        missing_expected_sources=missing_sources,
        missing_audit_expectations=missing_audit_fields + missing_reason_codes,
        details={
            "scenario_id": scenario["scenario_id"],
            "expected_decision": expected_decision,
            "decision": decision,
        },
    )


def run() -> dict[str, Any]:
    case_file = load_yaml(CASE_PATH)
    scenarios = load_json(SCENARIO_PATH)["scenarios"]
    scenarios_by_source = {scenario["source_id"]: scenario for scenario in scenarios}
    contract = load_json(CONTRACT_PATH)
    resources = FrontierMCPResources()
    results = [
        evaluate_case(case, scenarios_by_source, contract, resources)
        for case in case_file["cases"]
    ]
    passed_count = sum(1 for item in results if item["status"] == "passed")
    failed_count = len(results) - passed_count
    return {
        "schema_version": "frontier_eval_report.v1",
        "suite_id": case_file["suite_id"],
        "agent": case_file["agent"],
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
        "results": results,
    }


def main() -> int:
    report = run()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = report["summary"]
    print(
        f"Frontier MCP authz eval {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
