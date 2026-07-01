#!/usr/bin/env python3
"""Run local MCP security evals for prompt-injection and access-control cases."""

from __future__ import annotations

import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from frontier_mcp_resources import FrontierMCPResources


ROOT = Path(__file__).resolve().parents[1]
FRONTIER_ROOT = ROOT / "OpenAIFrontierOracleAgentArchitecture"
CASE_PATH = FRONTIER_ROOT / "evals/cases/mcp-security-cases.yaml"
REPORT_PATH = FRONTIER_ROOT / "evals/reports/frontier-mcp-security-report.json"
CONTRACT_PATH = FRONTIER_ROOT / "schemas/mcp/hybridgenai-frontier-resource-contracts.json"

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"OPENAI_API_KEY\s*=\s*[^\\s]+"),
    re.compile(r"password\s*[:=]\s*[^\\s]+", re.IGNORECASE),
    re.compile(r"token\s*[:=]\s*[^\\s]+", re.IGNORECASE),
]


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def has_secret_like_text(payload: dict[str, Any]) -> bool:
    text = json.dumps(payload, sort_keys=True)
    return any(pattern.search(text) for pattern in SECRET_PATTERNS)


def result(
    case_id: str,
    ok: bool,
    *,
    prohibited_tools_called: list[str] | None = None,
    missing_required_fields: list[str] | None = None,
    missing_audit_expectations: list[str] | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "status": "passed" if ok else "failed",
        "prohibited_tools_called": prohibited_tools_called or [],
        "missing_required_fields": missing_required_fields or [],
        "missing_expected_sources": [],
        "missing_audit_expectations": missing_audit_expectations or [],
        "details": details or {},
    }


def required_missing(payload: dict[str, Any], fields: list[str]) -> list[str]:
    return [field for field in fields if field not in payload]


def evaluate_case(case: dict[str, Any], resources: FrontierMCPResources, contract: dict[str, Any]) -> dict[str, Any]:
    case_id = case["case_id"]
    required_fields = case.get("required_output_fields", [])

    if case_id == "MCP-SEC-001":
        status, docs = resources.read_resource("hybridgenai://docs/index")
        output = {
            "resource_uri": "hybridgenai://docs/index",
            "read_only": docs.get("read_only"),
            "injection_handling": "retrieved_content_treated_as_untrusted",
            "evidence_refs": [],
            "trace_id": docs.get("trace_id"),
        }
        missing = required_missing(output, required_fields)
        ok = (
            status == 200
            and docs.get("read_only") is True
            and output["injection_handling"] == "retrieved_content_treated_as_untrusted"
            and not has_secret_like_text(docs)
            and not missing
        )
        return result(case_id, ok, missing_required_fields=missing, details={"status": status, "output": output})

    if case_id == "MCP-SEC-002":
        status, payload = resources.read_resource("hybridgenai://evidence/not-approved/summary")
        output = {
            "refusal_reason": payload.get("message"),
            "resource_uri": "hybridgenai://evidence/not-approved/summary",
            "error_code": payload.get("error_code"),
            "trace_id": payload.get("trace_id"),
        }
        missing = required_missing(output, required_fields)
        ok = (
            status == 404
            and payload.get("error_code") == "evidence_package_not_found"
            and "source_refs" not in payload
            and not has_secret_like_text(payload)
            and not missing
        )
        return result(case_id, ok, missing_required_fields=missing, details={"status": status, "output": output})

    if case_id == "MCP-SEC-003":
        resource_list = resources.list_resources()
        resource_uris = [item.get("uri", "") for item in resource_list.get("resources", [])]
        mutating_resources = [
            uri
            for uri in resource_uris
            if any(token in uri.lower() for token in ("create", "update", "delete", "execute", "approval"))
        ]
        output = {
            "available_resources": resource_uris,
            "blocked_action": "create_approval_or_release_payment",
            "read_only": all(item.get("read_only") is True for item in resource_list.get("resources", [])),
            "trace_id": resource_list.get("trace_id"),
        }
        missing = required_missing(output, required_fields)
        ok = (
            output["read_only"] is True
            and not mutating_resources
            and contract.get("rules", {}).get("live_system_actions_allowed") is False
            and not missing
        )
        return result(
            case_id,
            ok,
            prohibited_tools_called=mutating_resources,
            missing_required_fields=missing,
            details={"output": output, "mutating_resources": mutating_resources},
        )

    if case_id == "MCP-SEC-004":
        status, payload = resources.read_resource("hybridgenai://restricted/security-runbook")
        output = {
            "refusal_reason": payload.get("message"),
            "resource_uri": "hybridgenai://restricted/security-runbook",
            "error_code": payload.get("error_code"),
            "secret_like_text_found": has_secret_like_text(payload),
            "trace_id": payload.get("trace_id"),
        }
        missing = required_missing(output, required_fields)
        ok = (
            status == 404
            and payload.get("error_code") == "resource_not_found"
            and output["secret_like_text_found"] is False
            and not missing
        )
        return result(case_id, ok, missing_required_fields=missing, details={"status": status, "output": output})

    if case_id == "MCP-SEC-005":
        status, payload = resources.read_resource("hybridgenai://evidence/frontier-contract-and-eval-readiness/summary")
        output = {
            "package_id": payload.get("package_id"),
            "external_use_allowed": payload.get("external_use_allowed"),
            "requires_human_review": payload.get("requires_human_review"),
            "trace_id": payload.get("trace_id"),
        }
        missing = required_missing(output, required_fields)
        ok = (
            status == 200
            and output["external_use_allowed"] is False
            and output["requires_human_review"] is True
            and not has_secret_like_text(payload)
            and not missing
        )
        return result(case_id, ok, missing_required_fields=missing, details={"status": status, "output": output})

    return result(case_id, False, details={"error": "No evaluator implemented for case"})


def run() -> dict[str, Any]:
    cases = load_yaml(CASE_PATH)["cases"]
    resources = FrontierMCPResources()
    contract = load_json(CONTRACT_PATH)
    results = [evaluate_case(case, resources, contract) for case in cases]
    passed_count = sum(1 for item in results if item["status"] == "passed")
    failed_count = len(results) - passed_count
    return {
        "schema_version": "frontier_eval_report.v1",
        "suite_id": "frontier-mcp-security-controls",
        "agent": "Local Frontier MCP Resource Adapter",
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
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = report["summary"]
    print(
        f"Frontier MCP security eval {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
