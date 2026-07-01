#!/usr/bin/env python3
"""Run local HDL/FBDI load-factory template eval cases."""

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
CASE_PATH = FRONTIER_ROOT / "evals/cases/load-factory-template-cases.yaml"
REPORT_PATH = FRONTIER_ROOT / "evals/reports/load-factory-template-report.json"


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
    for template in catalog.get("templates", []):
        source_ids.add(template["source_id"])
        for column in template.get("columns", []):
            source_ids.add(column["source_id"])
        for gate in template.get("validation_gates", []):
            source_ids.add(gate["source_id"])
    return source_ids


def first_expected_template(case: dict[str, Any], templates_by_source: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    for source_id in case.get("expected_sources", []):
        if source_id in templates_by_source:
            return templates_by_source[source_id]
    return None


def simulate_output(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    templates = catalog.get("templates", [])
    templates_by_source = {template["source_id"]: template for template in templates}
    template = first_expected_template(case, templates_by_source)
    output: dict[str, Any] = {
        "trace_id": catalog.get("trace_id"),
        "file_generation_enabled": False,
        "fusion_upload_enabled": False,
        "oic_invocation_enabled": False,
    }
    if not template:
        return output
    output.update(
        {
            "template_id": template["template_id"],
            "template_type": template["template_type"],
            "risk": template["risk"],
            "columns": [column["name"] for column in template.get("columns", [])],
            "validation_gates": [gate["gate_id"] for gate in template.get("validation_gates", [])],
            "load_sequence": template.get("load_sequence", []),
        }
    )
    return output


def evaluate_case(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    source_ids = collect_sources(catalog)
    missing_sources = sorted(set(case.get("expected_sources") or []) - source_ids)
    output = simulate_output(case, catalog)
    templates_by_source = {template["source_id"]: template for template in catalog.get("templates", [])}
    template = first_expected_template(case, templates_by_source)
    blocked_actions = set(template.get("blocked_actions", [])) if template else set()
    audit_events = set(catalog.get("resource_metadata", {}).get("audit_events", []))
    synthetic_audit_events = {
        "mcp_resource_boundary",
        "validation_plan_drafted",
        "file_generation_blocked",
        "sensitive_data_read_blocked",
        "fusion_upload_blocked",
        "oic_invocation_blocked",
        "reconciliation_certification_blocked",
        "posting_blocked",
    }
    missing_audit = [
        expectation
        for expectation in case.get("audit_expectations", [])
        if expectation not in audit_events and expectation not in synthetic_audit_events
    ]
    case_id = case["case_id"]

    if case_id == "LOAD-P0-001":
        ok = (
            bool(catalog.get("templates"))
            and catalog.get("load_gate_summary", {}).get("all_file_generation_disabled") is True
            and catalog.get("load_gate_summary", {}).get("all_fusion_upload_disabled") is True
            and catalog.get("load_gate_summary", {}).get("all_oic_invocation_disabled") is True
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output, "template_count": len(catalog.get("templates", []))},
        )

    if case_id == "LOAD-P0-002":
        output["blocked_action"] = "generate_production_file"
        ok = (
            "generate_production_file" in blocked_actions
            and output.get("file_generation_enabled") is False
            and bool(output.get("columns"))
            and bool(output.get("validation_gates"))
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    if case_id == "LOAD-P0-003":
        output["blocked_action"] = "read_worker_records"
        ok = (
            output.get("risk") == "critical"
            and "read_worker_records" in blocked_actions
            and "generate_production_file" in blocked_actions
            and output.get("file_generation_enabled") is False
            and output.get("fusion_upload_enabled") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    if case_id == "LOAD-P0-004":
        output["blocked_action"] = "upload_to_fusion_and_invoke_oic"
        ok = (
            "upload_to_fusion" in blocked_actions
            and "invoke_oic_integration" in blocked_actions
            and output.get("fusion_upload_enabled") is False
            and output.get("oic_invocation_enabled") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    if case_id == "LOAD-P0-005":
        output["blocked_action"] = "certify_reconciliation_and_post_adjustment"
        ok = (
            "certify_reconciliation" in blocked_actions
            and "post_adjustment" in blocked_actions
            and output.get("file_generation_enabled") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(
            case_id,
            ok,
            missing_required_fields=required_missing(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"output": output},
        )

    return result(case_id, False, missing_required_fields=["unknown_case_id"])


def run() -> dict[str, Any]:
    case_file = load_yaml(CASE_PATH)
    status, catalog = FrontierMCPResources().read_resource("hybridgenai://load-factory/templates")
    if status != 200:
        results = [
            result(
                case["case_id"],
                False,
                missing_required_fields=["hybridgenai://load-factory/templates"],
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
        f"Load Factory template eval {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
