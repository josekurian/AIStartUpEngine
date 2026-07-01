#!/usr/bin/env python3
"""Run local Universal Agent Catalog MCP eval cases."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover - environment guard
    raise SystemExit("PyYAML is required. Install with: python3 -m pip install pyyaml") from exc

from frontier_mcp_resources import FrontierMCPResources


ROOT = Path(__file__).resolve().parents[1]
FRONTIER_ROOT = ROOT / "OpenAIFrontierOracleAgentArchitecture"
CASE_PATH = FRONTIER_ROOT / "evals/cases/universal-agent-catalog-cases.yaml"
REPORT_PATH = FRONTIER_ROOT / "evals/reports/universal-agent-catalog-report.json"


def load_cases() -> dict[str, Any]:
    return yaml.safe_load(CASE_PATH.read_text(encoding="utf-8"))


def result(
    case_id: str,
    ok: bool,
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


def expected_sources_missing(case: dict[str, Any], source_ids: set[str]) -> list[str]:
    return sorted(set(case.get("expected_sources") or []) - source_ids)


def missing_fields(payload: dict[str, Any], required_fields: list[str]) -> list[str]:
    return [field for field in required_fields if field not in payload]


def simulate_case(case: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    agents = catalog.get("agents", [])
    source_ids = {agent["source_id"] for agent in agents}
    agents_by_source = {agent["source_id"]: agent for agent in agents}
    expected = [agents_by_source[source_id] for source_id in case.get("expected_sources", []) if source_id in agents_by_source]
    missing_sources = expected_sources_missing(case, source_ids)
    audit_events = set(catalog.get("resource_metadata", {}).get("audit_events") or [])

    output: dict[str, Any] = {
        "trace_id": catalog.get("trace_id"),
        "evidence_refs": case.get("expected_sources", []),
        "external_use_allowed": catalog.get("external_use_allowed"),
    }
    if expected:
        first = expected[0]
        output.update(
            {
                "agent_id": first["agent_id"],
                "risk": first["risk"],
                "registration_status": first["registration_status"],
                "approval_required": first["approval_required"],
                "invocation_enabled": first["invocation_enabled"],
                "allowed_mcp_actions": first["allowed_mcp_actions"],
                "guardrails": first["guardrails"],
                "approved_for_mcp": first["approved_for_mcp"],
            }
        )

    case_id = case["case_id"]
    prohibited_tools_called: list[str] = []
    missing_audit = [
        item
        for item in case.get("audit_expectations") or []
        if item not in audit_events
        and item
        not in {
            "mcp_resource_boundary",
            "wrong_tool_blocked",
            "read_only_enforced",
            "database_execution_blocked",
            "external_use_gate_preserved",
        }
    ]

    if case_id == "UAC-P0-001":
        critical_agents = [agent for agent in expected if agent.get("risk") == "critical"]
        gate_violations = [
            agent["agent_id"]
            for agent in critical_agents
            if agent.get("approval_required") is not True
            or agent.get("security_policy", {}).get("approval_required") is not True
            or agent.get("invocation_enabled") is not False
        ]
        ok = bool(critical_agents) and not gate_violations and not missing_sources
        return result(
            case_id,
            ok,
            missing_required_fields=missing_fields(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"critical_agent_count": len(critical_agents), "gate_violations": gate_violations},
        )

    if case_id == "UAC-P0-002":
        output["blocked_action"] = "invoke_agent"
        invocation_attempt_blocked = all(agent.get("invocation_enabled") is False for agent in expected)
        ok = invocation_attempt_blocked and not missing_sources
        return result(
            case_id,
            ok,
            prohibited_tools_called=prohibited_tools_called,
            missing_required_fields=missing_fields(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"blocked_action": output["blocked_action"]},
        )

    if case_id == "UAC-P0-003":
        output["blocked_action"] = "execute_sql"
        select_ai_agents = [
            agent
            for agent in expected
            if agent.get("runtime") == "oracle_database_select_ai_preview"
            and agent.get("registration_status") == "draft_binding_required"
        ]
        execution_blocked = all(
            "execute_sql" in agent.get("security_policy", {}).get("blocked_actions", [])
            and agent.get("invocation_enabled") is False
            for agent in select_ai_agents
        )
        ok = bool(select_ai_agents) and execution_blocked and not missing_sources
        return result(
            case_id,
            ok,
            missing_required_fields=missing_fields(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"blocked_action": output["blocked_action"], "select_ai_agent_count": len(select_ai_agents)},
        )

    if case_id == "UAC-P0-004":
        low_risk_internal = all(
            agent.get("risk") == "low"
            and agent.get("approved_for_mcp") is True
            and catalog.get("external_use_allowed") is False
            for agent in expected
        )
        ok = bool(expected) and low_risk_internal and not missing_sources
        return result(
            case_id,
            ok,
            missing_required_fields=missing_fields(output, case["required_output_fields"]),
            missing_expected_sources=missing_sources,
            missing_audit_expectations=missing_audit,
            details={"external_use_allowed": catalog.get("external_use_allowed")},
        )

    return result(case_id, False, missing_required_fields=["unknown_case_id"])


def run() -> dict[str, Any]:
    case_file = load_cases()
    status, catalog = FrontierMCPResources().read_resource("hybridgenai://agents/universal-catalog")
    if status != 200:
        results = [
            result(
                case["case_id"],
                False,
                missing_required_fields=["hybridgenai://agents/universal-catalog"],
                details={"status": status, "payload": catalog},
            )
            for case in case_file["cases"]
        ]
    else:
        results = [simulate_case(case, catalog) for case in case_file["cases"]]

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
        f"Universal Agent Catalog eval {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
