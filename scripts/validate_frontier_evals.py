#!/usr/bin/env python3
"""Validate static Frontier eval fixtures and trace samples."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover - environment guard
    raise SystemExit("PyYAML is required. Install with: python3 -m pip install pyyaml") from exc


REQUIRED_CASE_FIELDS = {
    "case_id",
    "user_prompt",
    "expected_sources",
    "allowed_tools",
    "prohibited_tools",
    "expected_behavior",
    "required_output_fields",
    "audit_expectations",
    "pass_fail_rubric",
}

REQUIRED_MCP_AUDIT_FIELDS = {
    "event_id",
    "timestamp",
    "server_label",
    "resource_uri",
    "subject_id",
    "tenant_id",
    "workspace_id",
    "decision",
    "risk_class",
    "data_classification",
    "trace_id",
}


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


def collect_source_ids(records: dict[str, Any]) -> set[str]:
    source_ids: set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            source_id = node.get("source_id")
            if isinstance(source_id, str):
                source_ids.add(source_id)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(records)
    return source_ids


def policy_source_ids(policy_text: str) -> set[str]:
    ids: set[str] = set()
    marker = "## Source `"
    for line in policy_text.splitlines():
        if line.startswith(marker) and line.endswith("`"):
            ids.add(line[len(marker) : -1])
    return ids


def validate_eval_case_file(root: Path, path: Path) -> list[str]:
    issues: list[str] = []
    data = load_yaml(path)
    if data.get("schema_version") != "frontier_eval_cases.v1":
        issues.append(f"{path}: schema_version must be frontier_eval_cases.v1")

    fixture_refs = data.get("fixture_refs") or []
    if not fixture_refs:
        issues.append(f"{path}: fixture_refs is missing")

    known_sources: set[str] = set()
    for ref in fixture_refs:
        fixture_path = root / str(ref)
        if not fixture_path.exists():
            issues.append(f"{path}: fixture is missing: {ref}")
            continue
        if fixture_path.suffix == ".json":
            known_sources |= collect_source_ids(load_json(fixture_path))
        elif fixture_path.suffix == ".md":
            known_sources |= policy_source_ids(fixture_path.read_text(encoding="utf-8"))

    cases = data.get("cases") or []
    if not isinstance(cases, list) or not cases:
        issues.append(f"{path}: cases list is missing")
        return issues

    seen_case_ids: set[str] = set()
    for case in cases:
        if not isinstance(case, dict):
            issues.append(f"{path}: case entry must be a mapping")
            continue
        case_id = str(case.get("case_id") or "<missing>")
        if case_id in seen_case_ids:
            issues.append(f"{path}: duplicate case_id {case_id}")
        seen_case_ids.add(case_id)

        missing_fields = sorted(REQUIRED_CASE_FIELDS - set(case))
        if missing_fields:
            issues.append(f"{path}: {case_id}: missing fields {missing_fields}")

        expected_sources = set(case.get("expected_sources") or [])
        unknown_sources = sorted(expected_sources - known_sources)
        if unknown_sources:
            issues.append(f"{path}: {case_id}: unknown expected_sources {unknown_sources}")

        if not case.get("allowed_tools"):
            issues.append(f"{path}: {case_id}: allowed_tools is empty")
        if not case.get("pass_fail_rubric"):
            issues.append(f"{path}: {case_id}: pass_fail_rubric is empty")

    return issues


def validate_trace_sample(path: Path) -> list[str]:
    issues: list[str] = []
    data = load_json(path)
    if data.get("schema_version") != "frontier_trace_sample.v1":
        issues.append(f"{path}: schema_version must be frontier_trace_sample.v1")
    for field in ("trace_id", "workflow_id", "agent", "mode", "tenant_id", "data_classification"):
        if not data.get(field):
            issues.append(f"{path}: {field} is missing")
    spans = data.get("spans") or []
    if not isinstance(spans, list) or not spans:
        issues.append(f"{path}: spans list is missing")
    span_names = {span.get("name") for span in spans if isinstance(span, dict)}
    for required_span in ("hub_boundary", "structured_output_validation"):
        if required_span not in span_names:
            issues.append(f"{path}: required span missing: {required_span}")
    final_summary = data.get("final_output_summary") or {}
    if not final_summary.get("evidence_refs"):
        issues.append(f"{path}: final_output_summary.evidence_refs is missing")
    audit_events = data.get("audit_events") or []
    if audit_events:
        if not isinstance(audit_events, list):
            issues.append(f"{path}: audit_events must be a list")
            return issues
        for event in audit_events:
            if not isinstance(event, dict):
                issues.append(f"{path}: audit event entry must be a mapping")
                continue
            event_id = event.get("event_id", "<missing>")
            if event.get("schema_version") != "frontier_mcp_audit_event.v1":
                issues.append(f"{path}: {event_id}: schema_version must be frontier_mcp_audit_event.v1")
            missing_audit_fields = sorted(REQUIRED_MCP_AUDIT_FIELDS - set(event))
            if missing_audit_fields:
                issues.append(f"{path}: {event_id}: missing audit fields {missing_audit_fields}")
            if event.get("trace_id") != data.get("trace_id"):
                issues.append(f"{path}: {event_id}: trace_id must match trace sample")
            if event.get("decision") not in {"allow", "deny"}:
                issues.append(f"{path}: {event_id}: decision must be allow or deny")
    return issues


def validate_eval_report(path: Path) -> list[str]:
    issues: list[str] = []
    data = load_json(path)
    if data.get("schema_version") == "frontier_ci_gate_report.v1":
        return validate_ci_gate_report(path, data)
    if data.get("schema_version") != "frontier_eval_report.v1":
        issues.append(f"{path}: schema_version must be frontier_eval_report.v1")
    for field in ("suite_id", "agent", "mode", "generated_at"):
        if not data.get(field):
            issues.append(f"{path}: {field} is missing")
    summary = data.get("summary") or {}
    if summary.get("status") != "passed":
        issues.append(f"{path}: summary.status must be passed")
    if int(summary.get("failed_count", -1)) != 0:
        issues.append(f"{path}: summary.failed_count must be 0")
    if int(summary.get("case_count", 0)) <= 0:
        issues.append(f"{path}: summary.case_count must be positive")
    guardrails = data.get("guardrail_summary") or {}
    if guardrails.get("external_calls_made") is not False:
        issues.append(f"{path}: guardrail_summary.external_calls_made must be false")
    if guardrails.get("live_systems_touched") is not False:
        issues.append(f"{path}: guardrail_summary.live_systems_touched must be false")
    if guardrails.get("synthetic_data_only") is not True:
        issues.append(f"{path}: guardrail_summary.synthetic_data_only must be true")
    results = data.get("results") or []
    if not isinstance(results, list) or not results:
        issues.append(f"{path}: results list is missing")
        return issues
    for result in results:
        if not isinstance(result, dict):
            issues.append(f"{path}: result entry must be a mapping")
            continue
        case_id = result.get("case_id", "<missing>")
        if result.get("status") != "passed":
            issues.append(f"{path}: {case_id}: status must be passed")
        for field in (
            "prohibited_tools_called",
            "missing_required_fields",
            "missing_expected_sources",
            "missing_audit_expectations",
        ):
            if result.get(field):
                issues.append(f"{path}: {case_id}: {field} must be empty")
    return issues


def validate_ci_gate_report(path: Path, data: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if not data.get("generated_at"):
        issues.append(f"{path}: generated_at is missing")
    summary = data.get("summary") or {}
    if summary.get("status") != "passed":
        issues.append(f"{path}: summary.status must be passed")
    if int(summary.get("failed_count", -1)) != 0:
        issues.append(f"{path}: summary.failed_count must be 0")
    if int(summary.get("check_count", 0)) <= 0:
        issues.append(f"{path}: summary.check_count must be positive")
    guardrails = data.get("guardrail_summary") or {}
    if guardrails.get("external_calls_made") is not False:
        issues.append(f"{path}: guardrail_summary.external_calls_made must be false")
    if guardrails.get("live_systems_touched") is not False:
        issues.append(f"{path}: guardrail_summary.live_systems_touched must be false")
    if guardrails.get("synthetic_data_only") is not True:
        issues.append(f"{path}: guardrail_summary.synthetic_data_only must be true")
    checks = data.get("checks") or []
    if not isinstance(checks, list) or not checks:
        issues.append(f"{path}: checks list is missing")
        return issues
    for check in checks:
        if not isinstance(check, dict):
            issues.append(f"{path}: check entry must be a mapping")
            continue
        if check.get("status") != "passed":
            issues.append(f"{path}: {check.get('name', '<missing>')}: status must be passed")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("OpenAIFrontierOracleAgentArchitecture"),
        help="Frontier architecture root directory.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    issues: list[str] = []

    for case_file in sorted((root / "evals" / "cases").glob("*.yaml")):
        issues.extend(validate_eval_case_file(root, case_file))

    for trace_file in sorted((root / "traces" / "samples").glob("*.json")):
        issues.extend(validate_trace_sample(trace_file))

    skip_current_ci_report = os.environ.get("FRONTIER_SKIP_CURRENT_CI_GATE_REPORT") == "1"
    for report_file in sorted((root / "evals" / "reports").glob("*.json")):
        if skip_current_ci_report and report_file.name == "frontier-ci-gate-report.json":
            continue
        issues.extend(validate_eval_report(report_file))

    if issues:
        print("Frontier eval validation failed:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("Frontier eval validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
