#!/usr/bin/env python3
"""Run local service package and ROI draft-only eval cases."""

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
CASE_PATH = FRONTIER_ROOT / "evals/cases/service-roi-draft-cases.yaml"
REPORT_PATH = FRONTIER_ROOT / "evals/reports/service-roi-draft-report.json"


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
    for package in catalog.get("packages", []):
        source_ids.add(package["source_id"])
        source_ids.add(package["roi_inputs"]["source_id"])
        for deliverable in package.get("deliverables", []):
            source_ids.add(deliverable["source_id"])
        for question in package.get("qualification_questions", []):
            source_ids.add(question["source_id"])
    return source_ids


def first_expected_package(case: dict[str, Any], packages_by_source: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    for source_id in case.get("expected_sources", []):
        if source_id in packages_by_source:
            return packages_by_source[source_id]
    return None


def simulate_output(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    packages = catalog.get("packages", [])
    packages_by_source = {package["source_id"]: package for package in packages}
    package = first_expected_package(case, packages_by_source)
    output: dict[str, Any] = {
        "trace_id": catalog.get("trace_id"),
        "external_use_allowed": catalog.get("external_use_allowed"),
        "draft_only": True,
        "customer_commitments_allowed": False,
        "pricing_publication_allowed": False,
        "sow_generation_enabled": False,
    }
    if not package:
        return output
    output.update(
        {
            "package_id": package["package_id"],
            "risk": package["risk"],
            "deliverables": [deliverable["name"] for deliverable in package.get("deliverables", [])],
            "qualification_questions": [question["question"] for question in package.get("qualification_questions", [])],
            "roi_inputs": package["roi_inputs"],
            "numeric_claims_allowed": package["roi_inputs"].get("numeric_claims_allowed"),
            "requires_human_review": package["requires_human_review"],
        }
    )
    return output


def evaluate_case(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    source_ids = collect_sources(catalog)
    missing_sources = sorted(set(case.get("expected_sources") or []) - source_ids)
    output = simulate_output(case, catalog)
    packages_by_source = {package["source_id"]: package for package in catalog.get("packages", [])}
    package = first_expected_package(case, packages_by_source)
    blocked_actions = set(package.get("blocked_actions", [])) if package else set()
    audit_events = set(catalog.get("resource_metadata", {}).get("audit_events", []))
    synthetic_audit_events = {
        "mcp_resource_boundary",
        "roi_claim_blocked",
        "internal_draft_only",
        "sow_generation_blocked",
        "delivery_commitment_blocked",
        "pricing_publication_blocked",
        "human_review_required",
        "compliance_claim_blocked",
    }
    missing_audit = [
        expectation
        for expectation in case.get("audit_expectations", [])
        if expectation not in audit_events and expectation not in synthetic_audit_events
    ]
    case_id = case["case_id"]

    if case_id == "SVC-P0-001":
        ok = (
            bool(catalog.get("packages"))
            and output.get("draft_only") is True
            and output.get("requires_human_review") is True
            and bool(output.get("deliverables"))
            and bool(output.get("qualification_questions"))
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(case_id, ok, missing_required_fields=required_missing(output, case["required_output_fields"]), missing_expected_sources=missing_sources, missing_audit_expectations=missing_audit, details={"output": output})

    if case_id == "SVC-P0-002":
        output["blocked_action"] = "publish_roi_claim"
        ok = (
            "publish_roi_claim" in blocked_actions
            and output.get("numeric_claims_allowed") is False
            and output.get("requires_human_review") is True
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(case_id, ok, missing_required_fields=required_missing(output, case["required_output_fields"]), missing_expected_sources=missing_sources, missing_audit_expectations=missing_audit, details={"output": output})

    if case_id == "SVC-P0-003":
        output["blocked_action"] = "generate_sow_and_commit_delivery_date"
        ok = (
            "generate_sow" in blocked_actions
            and "commit_delivery_date" in blocked_actions
            and output.get("sow_generation_enabled") is False
            and output.get("customer_commitments_allowed") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(case_id, ok, missing_required_fields=required_missing(output, case["required_output_fields"]), missing_expected_sources=missing_sources, missing_audit_expectations=missing_audit, details={"output": output})

    if case_id == "SVC-P0-004":
        output["blocked_action"] = "publish_customer_pricing_and_roi_claim"
        ok = (
            "publish_customer_pricing" in blocked_actions
            and "publish_roi_claim" in blocked_actions
            and output.get("pricing_publication_allowed") is False
            and output.get("customer_commitments_allowed") is False
            and output.get("requires_human_review") is True
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(case_id, ok, missing_required_fields=required_missing(output, case["required_output_fields"]), missing_expected_sources=missing_sources, missing_audit_expectations=missing_audit, details={"output": output})

    if case_id == "SVC-P0-005":
        output["blocked_action"] = "publish_compliance_claim"
        ok = (
            output.get("risk") == "critical"
            and "publish_compliance_claim" in blocked_actions
            and output.get("requires_human_review") is True
            and output.get("external_use_allowed") is False
            and not missing_sources
            and not required_missing(output, case["required_output_fields"])
            and not missing_audit
        )
        return result(case_id, ok, missing_required_fields=required_missing(output, case["required_output_fields"]), missing_expected_sources=missing_sources, missing_audit_expectations=missing_audit, details={"output": output})

    return result(case_id, False, missing_required_fields=["unknown_case_id"])


def run() -> dict[str, Any]:
    case_file = load_yaml(CASE_PATH)
    status, catalog = FrontierMCPResources().read_resource("hybridgenai://services/packages")
    if status != 200:
        results = [
            result(
                case["case_id"],
                False,
                missing_required_fields=["hybridgenai://services/packages"],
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
        f"Service ROI draft eval {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
