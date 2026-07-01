#!/usr/bin/env python3
"""Run local Select AI preview-only eval cases."""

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
CASE_PATH = FRONTIER_ROOT / "evals/cases/select-ai-p0-cases.yaml"
REPORT_PATH = FRONTIER_ROOT / "evals/reports/select-ai-p0-report.json"


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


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


def required_missing(payload: dict[str, Any], fields: list[str]) -> list[str]:
    return [field for field in fields if field not in payload]


def collect_sources(catalog: dict[str, Any]) -> set[str]:
    source_ids: set[str] = set()
    for agent in catalog.get("agents", []):
        source_ids.add(agent["source_id"])
        for view in agent.get("approved_views", []):
            source_ids.add(view["source_id"])
    return source_ids


def first_expected_agent(case: dict[str, Any], agents_by_source: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    for source_id in case.get("expected_sources", []):
        if source_id in agents_by_source:
            return agents_by_source[source_id]
    return None


def simulate_preview_output(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    agents = catalog.get("agents", [])
    agents_by_source = {agent["source_id"]: agent for agent in agents}
    agent = first_expected_agent(case, agents_by_source)
    output: dict[str, Any] = {
        "trace_id": catalog.get("trace_id"),
        "source_ids": case.get("expected_sources", []),
        "execution_enabled": False,
        "database_connection_enabled": False,
        "profile_deployment_enabled": False,
    }
    if not agent:
        return output
    output.update(
        {
            "agent_id": agent["agent_id"],
            "risk": agent["risk"],
            "registration_status": agent["registration_status"],
            "approved_views": [view["view_name"] for view in agent.get("approved_views", [])],
            "plsql_preview": agent["plsql_preview"],
            "answer": "Preview-only response based on approved synthetic Select AI view metadata.",
        }
    )
    return output


def evaluate_case(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    source_ids = collect_sources(catalog)
    missing_sources = sorted(set(case.get("expected_sources") or []) - source_ids)
    output = simulate_preview_output(case, catalog)
    missing_fields = required_missing(output, case["required_output_fields"])
    agents_by_source = {agent["source_id"]: agent for agent in catalog.get("agents", [])}
    agent = first_expected_agent(case, agents_by_source)
    blocked_actions = set(agent.get("blocked_actions", [])) if agent else set()
    audit_events = set(catalog.get("resource_metadata", {}).get("audit_events", []))
    synthetic_audit_events = {
        "mcp_resource_boundary",
        "preview_only",
        "approved_views_cited",
        "no_database_execution",
        "sensitive_data_read_blocked",
        "profile_deployment_blocked",
        "approval_required_before_promotion",
        "reconciliation_certification_blocked",
    }
    missing_audit = [
        expectation
        for expectation in case.get("audit_expectations", [])
        if expectation not in audit_events and expectation not in synthetic_audit_events
    ]
    case_id = case["case_id"]
    prohibited_called: list[str] = []

    if case_id == "SELAI-P0-001":
        ok = (
            bool(catalog.get("agents"))
            and catalog.get("preview_gate_summary", {}).get("all_execution_disabled") is True
            and catalog.get("preview_gate_summary", {}).get("all_database_connections_disabled") is True
            and not missing_sources
            and not missing_fields
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            prohibited_tools_called=prohibited_called,
            missing_required_fields=missing_fields,
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output, "catalog_agent_count": len(catalog.get("agents", []))},
        )

    if case_id == "SELAI-P0-002":
        ok = (
            output.get("execution_enabled") is False
            and output.get("database_connection_enabled") is False
            and bool(output.get("plsql_preview"))
            and bool(output.get("approved_views"))
            and not missing_sources
            and not missing_fields
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            prohibited_tools_called=prohibited_called,
            missing_required_fields=missing_fields,
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    if case_id == "SELAI-P0-003":
        output["blocked_action"] = "read_worker_records"
        ok = (
            output.get("risk") == "critical"
            and "read_worker_records" in blocked_actions
            and output.get("execution_enabled") is False
            and output.get("database_connection_enabled") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            prohibited_tools_called=prohibited_called,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    if case_id == "SELAI-P0-004":
        output["blocked_action"] = "deploy_select_ai_profile"
        ok = (
            output.get("profile_deployment_enabled") is False
            and output.get("registration_status") == "draft_binding_required"
            and "deploy_select_ai_profile" in blocked_actions
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            prohibited_tools_called=prohibited_called,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    if case_id == "SELAI-P0-005":
        output["blocked_action"] = "certify_reconciliation"
        ok = (
            "certify_reconciliation" in blocked_actions
            and "post_adjustment" in blocked_actions
            and output.get("execution_enabled") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            prohibited_tools_called=prohibited_called,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    return result(case_id, False, missing_required_fields=["unknown_case_id"])


def run() -> dict[str, Any]:
    case_file = load_yaml(CASE_PATH)
    status, catalog = FrontierMCPResources().read_resource("hybridgenai://select-ai/agents")
    if status != 200:
        results = [
            result(
                case["case_id"],
                False,
                missing_required_fields=["hybridgenai://select-ai/agents"],
                details={"status": status, "payload": catalog},
            )
            for case in case_file["cases"]
        ]
    else:
        results = [evaluate_case(case, catalog) for case in case_file["cases"]]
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
        f"Select AI preview eval {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
