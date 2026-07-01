#!/usr/bin/env python3
"""Validate the local HG-CX-010 OpenAI Marketplace package."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REQUIRED_FILES = [
    "README.md",
    "agent_manifest_openai.yaml",
    "OpenAI-CX-010_Oracle_Demo_Preparation_Guide.docx",
    "schemas/kb_article_author_output.schema.json",
    "evals/openai_eval_plan.md",
    "phase1/STATUS.json",
    "phase1/SELECTION_MEMO.md",
    "phase1/RACI.json",
    "phase1/POC_SOW_DRAFT.md",
    "phase1/ORACLE_UNIQUENESS.md",
    "phase1/OPENAI_READINESS_BASELINE.json",
    "phase2/STATUS.json",
    "phase2/FDD.json",
    "phase2/TDD.json",
    "phase2/RBAC_MATRIX.json",
    "phase2/HUB_TOOL_CONTRACT.json",
    "phase2/FUSION_REST_CONTRACT.json",
    "phase2/REVIEWER_WORKFLOW.md",
    "phase3/STATUS.json",
    "phase3/BUILD_SPEC.json",
    "phase4/STATUS.json",
    "phase4/PERF_BASELINE.json",
    "phase4/SECURITY_QA_PLAN.json",
    "phase4/TRACE_REVIEW_CHECKLIST.md",
    "phase5/STATUS.json",
    "phase5/FEEDBACK_SCHEMA.json",
    "phase5/EVAL_RELEASE_REPORT.json",
    "phase6/STATUS.json",
    "phase6/PILOT_RUNBOOK.md",
    "phase6/UPGRADE_PATH.md",
    "phase6/MARKETPLACE_SUBMISSION_CHECKLIST.md",
    "deployment/REQUIREMENTS.json",
    "testing/TEST_PLAN.json",
    "testing/fixtures/sample_sr_cluster.json",
    "testing/fixtures/expected_article_shape.json",
    "ops/AGENT_ROSTER.json",
    "ops/last_cycle.json",
    "docs/GROK_DEMO_GUIDE_REVIEW.md",
    "compliance/ORACLE_MARKETPLACE_REQUIREMENTS_MATRIX.json",
    "compliance/TESTING_AND_VALIDATION_EVIDENCE.json",
    "compliance/SECURITY_AND_COMPLIANCE_VERIFICATION.md",
    "compliance/CUSTOMER_UNIQUE_VALUE_BRIEF.md",
    "compliance/READINESS_DECISION.md"
]


JSON_FILES = [path for path in REQUIRED_FILES if path.endswith(".json")]


def main() -> int:
    missing = [path for path in REQUIRED_FILES if not (ROOT / path).exists()]
    if missing:
        print("Missing required files:")
        for path in missing:
            print(f" - {path}")
        return 1

    for rel_path in JSON_FILES:
        with (ROOT / rel_path).open("r", encoding="utf-8") as handle:
            json.load(handle)

    schema = json.loads((ROOT / "schemas/kb_article_author_output.schema.json").read_text())
    expected = json.loads((ROOT / "testing/fixtures/expected_article_shape.json").read_text())
    required = set(schema["required"])
    missing_fields = sorted(required - set(expected))
    if missing_fields:
        print("Fixture is missing schema-required fields:")
        for field in missing_fields:
            print(f" - {field}")
        return 1

    if expected.get("requires_human_review") is not True:
        print("Fixture must require human review.")
        return 1

    dedup = expected.get("dedup_report", {})
    if dedup.get("checked_existing_kb") is not True:
        print("Fixture must include a completed dedup check.")
        return 1

    if len(expected.get("solution_steps", [])) < 3:
        print("Fixture must include at least three solution steps.")
        return 1

    matrix = json.loads((ROOT / "compliance/ORACLE_MARKETPLACE_REQUIREMENTS_MATRIX.json").read_text())
    allowed_statuses = {"satisfied", "oracle_review_required"}
    bad_requirements = [
        req["id"]
        for req in matrix.get("requirements", [])
        if req.get("package_status") not in allowed_statuses
    ]
    if bad_requirements:
        print("Compliance matrix contains unsupported package statuses:")
        for req_id in bad_requirements:
            print(f" - {req_id}")
        return 1

    if matrix.get("certification_status") != "not_oracle_certified":
        print("Certification status must remain explicit until Oracle certification evidence exists.")
        return 1

    print("HG-CX-010 OpenAI Marketplace package validation passed.")
    print(f"Checked {len(REQUIRED_FILES)} files under {ROOT}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

