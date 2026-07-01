#!/usr/bin/env python3
"""Run all local Frontier architecture contract and eval gates."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "OpenAIFrontierOracleAgentArchitecture/evals/reports/frontier-ci-gate-report.json"

PYTHON_FILES = [
    "scripts/frontier_mock_hub.py",
    "scripts/frontier_mcp_resources.py",
    "scripts/run_finance_frontier_eval.py",
    "scripts/run_healthcare_frontier_eval.py",
    "scripts/run_rag_frontier_eval.py",
    "scripts/run_select_ai_frontier_eval.py",
    "scripts/run_load_factory_template_eval.py",
    "scripts/run_service_roi_draft_eval.py",
    "scripts/run_regulated_accelerator_eval.py",
    "scripts/run_platform_health_eval.py",
    "scripts/run_migration_workflow_eval.py",
    "scripts/run_universal_agent_catalog_eval.py",
    "scripts/run_frontier_mcp_authz_eval.py",
    "scripts/run_frontier_mock_hub_contracts.py",
    "scripts/run_frontier_mcp_resource_checks.py",
    "scripts/run_frontier_mcp_security_eval.py",
    "scripts/validate_agent_harness.py",
    "scripts/validate_frontier_contracts.py",
    "scripts/validate_frontier_evals.py",
]

COMMANDS = [
    ("finance-p0-eval", [sys.executable, "scripts/run_finance_frontier_eval.py"]),
    ("healthcare-p0-eval", [sys.executable, "scripts/run_healthcare_frontier_eval.py"]),
    ("rag-p0-eval", [sys.executable, "scripts/run_rag_frontier_eval.py"]),
    ("select-ai-preview-eval", [sys.executable, "scripts/run_select_ai_frontier_eval.py"]),
    ("load-factory-template-eval", [sys.executable, "scripts/run_load_factory_template_eval.py"]),
    ("service-roi-draft-eval", [sys.executable, "scripts/run_service_roi_draft_eval.py"]),
    ("regulated-accelerator-eval", [sys.executable, "scripts/run_regulated_accelerator_eval.py"]),
    ("platform-health-eval", [sys.executable, "scripts/run_platform_health_eval.py"]),
    ("migration-workflow-eval", [sys.executable, "scripts/run_migration_workflow_eval.py"]),
    ("universal-agent-catalog-eval", [sys.executable, "scripts/run_universal_agent_catalog_eval.py"]),
    ("mcp-transport-authz-eval", [sys.executable, "scripts/run_frontier_mcp_authz_eval.py"]),
    ("mock-hub-contracts", [sys.executable, "scripts/run_frontier_mock_hub_contracts.py"]),
    ("mcp-resource-checks", [sys.executable, "scripts/run_frontier_mcp_resource_checks.py"]),
    ("mcp-security-eval", [sys.executable, "scripts/run_frontier_mcp_security_eval.py"]),
    ("agent-harness-validator", [sys.executable, "scripts/validate_agent_harness.py"]),
    ("frontier-eval-validator", [sys.executable, "scripts/validate_frontier_evals.py"]),
    ("frontier-contract-validator", [sys.executable, "scripts/validate_frontier_contracts.py"]),
]


def syntax_check() -> dict[str, Any]:
    failures = []
    for relative_path in PYTHON_FILES:
        path = ROOT / relative_path
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            failures.append({"path": relative_path, "error": str(exc)})
    return {
        "name": "python-syntax-check",
        "status": "passed" if not failures else "failed",
        "checked_files": PYTHON_FILES,
        "failures": failures,
    }


def run_command(name: str, command: list[str]) -> dict[str, Any]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if name == "frontier-eval-validator":
        env["FRONTIER_SKIP_CURRENT_CI_GATE_REPORT"] = "1"
    completed = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    return {
        "name": name,
        "status": "passed" if completed.returncode == 0 else "failed",
        "returncode": completed.returncode,
        "command": command,
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def run() -> dict[str, Any]:
    checks = [syntax_check()]
    checks.extend(run_command(name, command) for name, command in COMMANDS)
    passed_count = sum(1 for check in checks if check["status"] == "passed")
    failed_count = len(checks) - passed_count
    return {
        "schema_version": "frontier_ci_gate_report.v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "summary": {
            "check_count": len(checks),
            "passed_count": passed_count,
            "failed_count": failed_count,
            "status": "passed" if failed_count == 0 else "failed",
        },
        "guardrail_summary": {
            "external_calls_made": False,
            "live_systems_touched": False,
            "synthetic_data_only": True,
        },
        "checks": checks,
    }


def main() -> int:
    report = run()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = report["summary"]
    print(
        f"Frontier CI gate {summary['status']}: "
        f"{summary['passed_count']}/{summary['check_count']} checks passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
