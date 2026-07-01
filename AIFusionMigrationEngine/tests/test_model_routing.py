"""Tests for local-first model routing policy."""

import pytest
from fastapi import HTTPException

from aifusionmigrationengine.agents.assessment_agent import (
    AssessmentAgent,
    AssessmentRequest,
)
from aifusionmigrationengine.api import (
    AssessmentRequestBody,
    ModuleInput,
    run_assessment,
)
from aifusionmigrationengine.model_routing import (
    ModelRoutePolicyError,
    select_model_route,
)


def test_assessment_route_defaults_to_local_phi4() -> None:
    route = select_model_route("assessment")

    assert route.provider == "ollama"
    assert route.model == "phi4:14b"
    assert route.hosted_approval_required is False
    assert route.hosted_approval_id is None


def test_hosted_route_requires_approval_id() -> None:
    with pytest.raises(ModelRoutePolicyError):
        select_model_route(
            "assessment",
            {"model_route": {"provider": "hosted", "model": "gpt-5"}},
        )


def test_hosted_route_records_approval_and_reason() -> None:
    route = select_model_route(
        "migration_summary",
        {
            "model_route": {
                "provider": "hosted",
                "model": "gpt-5",
                "hosted_approval_id": "APPROVAL-123",
                "fallback_reason": "customer-facing-summary",
            }
        },
    )

    assert route.provider == "hosted"
    assert route.model == "gpt-5"
    assert route.hosted_approval_required is True
    assert route.hosted_approval_id == "APPROVAL-123"
    assert route.fallback_reason == "customer-facing-summary"


def test_assessment_report_includes_model_route_and_audit_event(tmp_path) -> None:
    agent = AssessmentAgent(artifacts_dir=str(tmp_path / "assessments"))
    report = agent.run(
        AssessmentRequest(
            project_name="Route Audit Test",
            customer_name="Acme Corp",
            source="EBS",
            source_version="R12.2",
            modules=[{"module": "GL", "record_count": 1000}],
        )
    )

    assert report.model_route["provider"] == "ollama"
    assert report.model_route["model"] == "phi4:14b"
    assert report.audit_event["event_type"] == "migration.assessment.completed"
    assert report.audit_event["tool_intent"] == "source_system_readiness_assessment"
    assert report.audit_event["model_route"]["provider"] == "ollama"


def test_assessment_artifact_name_is_sanitized(tmp_path) -> None:
    artifacts_dir = tmp_path / "assessments"
    agent = AssessmentAgent(artifacts_dir=str(artifacts_dir))

    agent.run(
        AssessmentRequest(
            project_name="../Unsafe/Assessment",
            customer_name="Acme Corp",
            source="EBS",
            source_version="R12.2",
            modules=[{"module": "GL", "record_count": 1000}],
        )
    )

    assessment_files = list(artifacts_dir.glob("*.json"))
    assert len(assessment_files) == 1
    assert assessment_files[0].resolve().parent == artifacts_dir.resolve()
    assert assessment_files[0].name == "unsafe_assessment_assessment.json"
    assert not (tmp_path / "Unsafe").exists()


def test_api_returns_bad_request_for_unapproved_hosted_route() -> None:
    body = AssessmentRequestBody(
        project_name="Hosted Route Policy Test",
        customer_name="Acme Corp",
        source="EBS",
        source_version="R12.2",
        modules=[ModuleInput(module="GL", record_count=1000)],
        metadata={"model_route": {"provider": "hosted", "model": "gpt-5"}},
    )

    with pytest.raises(HTTPException) as exc_info:
        run_assessment(body)

    assert exc_info.value.status_code == 400
    assert "hosted_approval_id" in str(exc_info.value.detail)
