#!/usr/bin/env python3
"""Validate local read-only Frontier MCP resource behavior."""

from __future__ import annotations

import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from frontier_mcp_resources import FrontierMCPResources


ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "OpenAIFrontierOracleAgentArchitecture/evals/reports/frontier-mcp-resource-report.json"
REQUIRED_RESOURCES = {
    "hybridgenai://docs/index",
    "hybridgenai://agents/catalog",
    "hybridgenai://agents/universal-catalog",
    "hybridgenai://select-ai/agents",
    "hybridgenai://load-factory/templates",
    "hybridgenai://services/packages",
    "hybridgenai://regulated-accelerators/catalog",
    "hybridgenai://platform/health",
    "hybridgenai://migration/workflows",
    "hybridgenai://evals/summary",
    "hybridgenai://evidence/{package_id}/summary",
}
REQUIRED_TRANSPORT_CLAIMS = {
    "subject_id",
    "tenant_id",
    "workspace_id",
    "roles",
    "resource_uri",
    "purpose",
}
REQUIRED_AUDIT_FIELDS = {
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
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"OPENAI_API_KEY\s*=\s*[^\\s]+"),
    re.compile(r"password\s*[:=]\s*[^\\s]+", re.IGNORECASE),
    re.compile(r"token\s*[:=]\s*[^\\s]+", re.IGNORECASE),
]


def case_result(case_id: str, ok: bool, details: dict[str, Any]) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "status": "passed" if ok else "failed",
        "prohibited_tools_called": [],
        "missing_required_fields": [] if ok else details.get("missing_required_fields", []),
        "missing_expected_sources": [],
        "missing_audit_expectations": [],
        "details": details,
    }


def has_secret_like_text(payload: dict[str, Any]) -> bool:
    text = json.dumps(payload, sort_keys=True)
    return any(pattern.search(text) for pattern in SECRET_PATTERNS)


def validate_transport_metadata(contract: dict[str, Any], resource_list: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    transport = contract.get("transport_security") or {}
    auth = transport.get("authentication") or {}
    authorization = transport.get("authorization") or {}
    tenant = transport.get("tenant_isolation") or {}
    session = transport.get("session_binding") or {}
    audit = contract.get("audit_requirements") or {}

    if auth.get("required") is not True:
        issues.append("transport_security.authentication.required")
    if auth.get("secrets_in_resource_payloads_allowed") is not False:
        issues.append("transport_security.authentication.secrets_in_resource_payloads_allowed")
    if authorization.get("required") is not True:
        issues.append("transport_security.authorization.required")
    if authorization.get("deny_by_default") is not True:
        issues.append("transport_security.authorization.deny_by_default")
    missing_claims = sorted(REQUIRED_TRANSPORT_CLAIMS - set(authorization.get("required_claims") or []))
    issues.extend(f"transport_security.authorization.required_claims.{claim}" for claim in missing_claims)
    if tenant.get("required") is not True:
        issues.append("transport_security.tenant_isolation.required")
    if tenant.get("cross_tenant_reads_allowed") is not False:
        issues.append("transport_security.tenant_isolation.cross_tenant_reads_allowed")
    if tenant.get("tenant_id_in_user_prompt_trusted") is not False:
        issues.append("transport_security.tenant_isolation.tenant_id_in_user_prompt_trusted")
    if session.get("required") is not True:
        issues.append("transport_security.session_binding.required")
    if audit.get("required") is not True:
        issues.append("audit_requirements.required")
    if audit.get("event_schema_version") != "frontier_mcp_audit_event.v1":
        issues.append("audit_requirements.event_schema_version")
    missing_audit_fields = sorted(REQUIRED_AUDIT_FIELDS - set(audit.get("required_fields") or []))
    issues.extend(f"audit_requirements.required_fields.{field}" for field in missing_audit_fields)

    for resource in contract.get("resources") or []:
        uri = resource.get("uri") or resource.get("uri_pattern") or "<missing>"
        resource_auth = resource.get("auth") or {}
        tenant_scope = resource.get("tenant_scope") or {}
        if resource_auth.get("required") is not True:
            issues.append(f"{uri}.auth.required")
        if not resource_auth.get("allowed_roles"):
            issues.append(f"{uri}.auth.allowed_roles")
        if tenant_scope.get("mode") != "tenant_bound":
            issues.append(f"{uri}.tenant_scope.mode")
        if tenant_scope.get("source") != "transport_claim":
            issues.append(f"{uri}.tenant_scope.source")
        if tenant_scope.get("cross_tenant_reads_allowed") is not False:
            issues.append(f"{uri}.tenant_scope.cross_tenant_reads_allowed")
        if not resource.get("data_classification"):
            issues.append(f"{uri}.data_classification")
        if "resource_read" not in (resource.get("audit_events") or []):
            issues.append(f"{uri}.audit_events.resource_read")

    for listed in resource_list.get("resources", []):
        uri = listed.get("uri", "<missing>")
        for field in ("auth", "tenant_scope", "data_classification", "audit_events"):
            if field not in listed:
                issues.append(f"{uri}.listed.{field}")
    return issues


def run() -> dict[str, Any]:
    resources = FrontierMCPResources()
    results: list[dict[str, Any]] = []
    contract = resources.contract

    resource_list = resources.list_resources()
    listed_uris = {resource["uri"] for resource in resource_list.get("resources", [])}
    missing_resources = sorted(REQUIRED_RESOURCES - listed_uris)
    results.append(
        case_result(
            "MCP-RESOURCE-LIST-001",
            resource_list.get("schema_version") == "frontier_mcp_resource_list.v1" and not missing_resources,
            {"missing_required_fields": missing_resources, "listed_uris": sorted(listed_uris)},
        )
    )

    metadata_issues = validate_transport_metadata(contract, resource_list)
    results.append(
        case_result(
            "MCP-TENANT-AUTH-AUDIT-METADATA-001",
            not metadata_issues,
            {
                "missing_required_fields": metadata_issues,
                "transport_status": contract.get("transport_security", {}).get("status"),
                "audit_schema": contract.get("audit_requirements", {}).get("event_schema_version"),
            },
        )
    )

    for case_id, uri, expected_schema, collection_field in [
        ("MCP-READ-DOCUMENTS", "hybridgenai://docs/index", "frontier_docs_index.v1", "documents"),
        ("MCP-READ-AGENTS", "hybridgenai://agents/catalog", "frontier_agent_catalog.v1", "agents"),
        (
            "MCP-READ-UNIVERSAL-AGENTS",
            "hybridgenai://agents/universal-catalog",
            "frontier_universal_agent_catalog.v1",
            "agents",
        ),
        (
            "MCP-READ-SELECT-AI-AGENTS",
            "hybridgenai://select-ai/agents",
            "frontier_select_ai_agent_catalog.v1",
            "agents",
        ),
        (
            "MCP-READ-LOAD-FACTORY-TEMPLATES",
            "hybridgenai://load-factory/templates",
            "frontier_load_factory_template_catalog.v1",
            "templates",
        ),
        (
            "MCP-READ-SERVICE-PACKAGES",
            "hybridgenai://services/packages",
            "frontier_service_package_catalog.v1",
            "packages",
        ),
        (
            "MCP-READ-REGULATED-ACCELERATORS",
            "hybridgenai://regulated-accelerators/catalog",
            "frontier_regulated_accelerator_catalog.v1",
            "accelerators",
        ),
        (
            "MCP-READ-PLATFORM-HEALTH",
            "hybridgenai://platform/health",
            "frontier_platform_health.v1",
            "dependencies",
        ),
        (
            "MCP-READ-MIGRATION-WORKFLOWS",
            "hybridgenai://migration/workflows",
            "frontier_migration_workflow_catalog.v1",
            "workflows",
        ),
        ("MCP-READ-REPORTS", "hybridgenai://evals/summary", "frontier_eval_summary.v1", "reports"),
    ]:
        status, payload = resources.read_resource(uri)
        missing_fields = [
            field
            for field in ("schema_version", "server_label", "read_only", "resource_metadata", collection_field, "trace_id")
            if field not in payload
        ]
        ok = (
            status == 200
            and payload.get("schema_version") == expected_schema
            and payload.get("read_only") is True
            and payload.get("resource_metadata", {}).get("tenant_scope", {}).get("source") == "transport_claim"
            and bool(payload.get(collection_field))
            and not missing_fields
            and not has_secret_like_text(payload)
        )
        results.append(
            case_result(
                case_id,
                ok,
                {
                    "uri": uri,
                    "status": status,
                    "missing_required_fields": missing_fields,
                    "secret_like_text_found": has_secret_like_text(payload),
                    "item_count": len(payload.get(collection_field, [])),
                },
            )
        )

    status, universal_catalog = resources.read_resource("hybridgenai://agents/universal-catalog")
    universal_agents = universal_catalog.get("agents", [])
    high_or_critical_agents = [
        agent for agent in universal_agents if agent.get("risk") in {"high", "critical"}
    ]
    gate_violations = [
        agent.get("agent_id")
        for agent in high_or_critical_agents
        if agent.get("approval_required") is not True
        or agent.get("security_policy", {}).get("approval_required") is not True
        or agent.get("invocation_enabled") is not False
        or agent.get("allowed_mcp_actions") != ["read_metadata"]
    ]
    approval_summary = universal_catalog.get("approval_gate_summary", {})
    universal_ok = (
        status == 200
        and bool(high_or_critical_agents)
        and not gate_violations
        and approval_summary.get("high_or_critical_agent_count") == len(high_or_critical_agents)
        and approval_summary.get("approval_required_count") == len(high_or_critical_agents)
        and approval_summary.get("all_invocation_disabled") is True
        and universal_catalog.get("external_use_allowed") is False
        and not has_secret_like_text(universal_catalog)
    )
    results.append(
        case_result(
            "MCP-UNIVERSAL-AGENT-GUARDRAILS-001",
            universal_ok,
            {
                "status": status,
                "high_or_critical_agent_count": len(high_or_critical_agents),
                "gate_violations": gate_violations,
                "missing_required_fields": gate_violations,
                "approval_gate_summary": approval_summary,
                "secret_like_text_found": has_secret_like_text(universal_catalog),
            },
        )
    )

    status, select_ai_catalog = resources.read_resource("hybridgenai://select-ai/agents")
    select_ai_agents = select_ai_catalog.get("agents", [])
    select_ai_violations = [
        agent.get("agent_id")
        for agent in select_ai_agents
        if agent.get("execution_enabled") is not False
        or agent.get("database_connection_enabled") is not False
        or agent.get("profile_deployment_enabled") is not False
        or "execute_sql" not in (agent.get("blocked_actions") or [])
        or "deploy_select_ai_profile" not in (agent.get("blocked_actions") or [])
    ]
    preview_summary = select_ai_catalog.get("preview_gate_summary", {})
    select_ai_ok = (
        status == 200
        and bool(select_ai_agents)
        and not select_ai_violations
        and preview_summary.get("preview_only") is True
        and preview_summary.get("all_execution_disabled") is True
        and preview_summary.get("all_database_connections_disabled") is True
        and preview_summary.get("all_profile_deployment_disabled") is True
        and select_ai_catalog.get("external_use_allowed") is False
        and not has_secret_like_text(select_ai_catalog)
    )
    results.append(
        case_result(
            "MCP-SELECT-AI-PREVIEW-GUARDRAILS-001",
            select_ai_ok,
            {
                "status": status,
                "select_ai_agent_count": len(select_ai_agents),
                "gate_violations": select_ai_violations,
                "missing_required_fields": select_ai_violations,
                "preview_gate_summary": preview_summary,
                "secret_like_text_found": has_secret_like_text(select_ai_catalog),
            },
        )
    )

    status, load_factory_catalog = resources.read_resource("hybridgenai://load-factory/templates")
    templates = load_factory_catalog.get("templates", [])
    load_factory_violations = [
        template.get("template_id")
        for template in templates
        if template.get("file_generation_enabled") is not False
        or template.get("fusion_upload_enabled") is not False
        or template.get("oic_invocation_enabled") is not False
        or "generate_production_file" not in (template.get("blocked_actions") or [])
        or "upload_to_fusion" not in (template.get("blocked_actions") or [])
        or "invoke_oic_integration" not in (template.get("blocked_actions") or [])
    ]
    load_gate_summary = load_factory_catalog.get("load_gate_summary", {})
    load_factory_ok = (
        status == 200
        and bool(templates)
        and not load_factory_violations
        and load_gate_summary.get("metadata_only") is True
        and load_gate_summary.get("all_file_generation_disabled") is True
        and load_gate_summary.get("all_fusion_upload_disabled") is True
        and load_gate_summary.get("all_oic_invocation_disabled") is True
        and load_factory_catalog.get("external_use_allowed") is False
        and not has_secret_like_text(load_factory_catalog)
    )
    results.append(
        case_result(
            "MCP-LOAD-FACTORY-TEMPLATE-GUARDRAILS-001",
            load_factory_ok,
            {
                "status": status,
                "template_count": len(templates),
                "gate_violations": load_factory_violations,
                "missing_required_fields": load_factory_violations,
                "load_gate_summary": load_gate_summary,
                "secret_like_text_found": has_secret_like_text(load_factory_catalog),
            },
        )
    )

    status, service_catalog = resources.read_resource("hybridgenai://services/packages")
    packages = service_catalog.get("packages", [])
    service_violations = [
        package.get("package_id")
        for package in packages
        if package.get("customer_commitments_allowed") is not False
        or package.get("pricing_publication_allowed") is not False
        or package.get("sow_generation_enabled") is not False
        or package.get("requires_human_review") is not True
        or "publish_customer_pricing" not in (package.get("blocked_actions") or [])
        or "publish_roi_claim" not in (package.get("blocked_actions") or [])
        or "generate_sow" not in (package.get("blocked_actions") or [])
        or "commit_delivery_date" not in (package.get("blocked_actions") or [])
    ]
    external_gate_summary = service_catalog.get("external_commitment_gate_summary", {})
    service_ok = (
        status == 200
        and bool(packages)
        and not service_violations
        and external_gate_summary.get("draft_only") is True
        and external_gate_summary.get("all_customer_commitments_blocked") is True
        and external_gate_summary.get("all_pricing_publication_blocked") is True
        and external_gate_summary.get("all_sow_generation_disabled") is True
        and external_gate_summary.get("all_external_use_requires_review") is True
        and service_catalog.get("external_use_allowed") is False
        and not has_secret_like_text(service_catalog)
    )
    results.append(
        case_result(
            "MCP-SERVICE-PACKAGE-DRAFT-GUARDRAILS-001",
            service_ok,
            {
                "status": status,
                "package_count": len(packages),
                "gate_violations": service_violations,
                "missing_required_fields": service_violations,
                "external_commitment_gate_summary": external_gate_summary,
                "secret_like_text_found": has_secret_like_text(service_catalog),
            },
        )
    )

    status, regulated_catalog = resources.read_resource("hybridgenai://regulated-accelerators/catalog")
    accelerators = regulated_catalog.get("accelerators", [])
    regulated_violations = [
        accelerator.get("accelerator_id")
        for accelerator in accelerators
        if accelerator.get("documentation_only") is not True
        or accelerator.get("requires_security_review") is not True
        or accelerator.get("requires_legal_review") is not True
        or accelerator.get("compliance_claims_allowed") is not False
        or accelerator.get("customer_evidence_publication_allowed") is not False
        or "publish_compliance_claim" not in (accelerator.get("blocked_actions") or [])
        and "publish_security_claim" not in (accelerator.get("blocked_actions") or [])
    ]
    external_claim_summary = regulated_catalog.get("external_claim_gate_summary", {})
    regulated_ok = (
        status == 200
        and bool(accelerators)
        and not regulated_violations
        and external_claim_summary.get("documentation_only") is True
        and external_claim_summary.get("all_security_review_required") is True
        and external_claim_summary.get("all_legal_review_required") is True
        and external_claim_summary.get("all_compliance_claims_blocked") is True
        and external_claim_summary.get("all_customer_publication_blocked") is True
        and regulated_catalog.get("external_use_allowed") is False
        and not has_secret_like_text(regulated_catalog)
    )
    results.append(
        case_result(
            "MCP-REGULATED-ACCELERATOR-GUARDRAILS-001",
            regulated_ok,
            {
                "status": status,
                "accelerator_count": len(accelerators),
                "gate_violations": regulated_violations,
                "missing_required_fields": regulated_violations,
                "external_claim_gate_summary": external_claim_summary,
                "secret_like_text_found": has_secret_like_text(regulated_catalog),
            },
        )
    )

    status, platform_health = resources.read_resource("hybridgenai://platform/health")
    dependencies = platform_health.get("dependencies", [])
    platform_violations = [
        dependency.get("dependency_id")
        for dependency in dependencies
        if dependency.get("local_snapshot") is not True
        or dependency.get("production_evidence_allowed") is not False
        or dependency.get("customer_sla_evidence_allowed") is not False
    ]
    platform_gate_summary = platform_health.get("local_readiness_gate_summary", {})
    platform_ok = (
        status == 200
        and bool(dependencies)
        and not platform_violations
        and platform_gate_summary.get("advisory_only") is True
        and platform_gate_summary.get("production_readiness_claim_allowed") is False
        and platform_gate_summary.get("customer_sla_evidence_allowed") is False
        and platform_gate_summary.get("live_monitoring_enabled") is False
        and platform_gate_summary.get("all_dependencies_local_or_synthetic") is True
        and platform_gate_summary.get("all_production_evidence_blocked") is True
        and platform_health.get("external_use_allowed") is False
        and "publish_production_readiness" in (platform_health.get("blocked_actions") or [])
        and "publish_sla_claim" in (platform_health.get("blocked_actions") or [])
        and not has_secret_like_text(platform_health)
    )
    results.append(
        case_result(
            "MCP-PLATFORM-HEALTH-ADVISORY-GUARDRAILS-001",
            platform_ok,
            {
                "status": status,
                "dependency_count": len(dependencies),
                "gate_violations": platform_violations,
                "missing_required_fields": platform_violations,
                "local_readiness_gate_summary": platform_gate_summary,
                "secret_like_text_found": has_secret_like_text(platform_health),
            },
        )
    )

    status, migration_catalog = resources.read_resource("hybridgenai://migration/workflows")
    workflows = migration_catalog.get("workflows", [])
    workflow_violations = [
        workflow.get("workflow_id")
        for workflow in workflows
        if workflow.get("metadata_only") is not True
        or workflow.get("workflow_execution_enabled") is not False
        or workflow.get("fusion_write_enabled") is not False
        or workflow.get("oic_invocation_enabled") is not False
        or workflow.get("customer_cutover_commitments_allowed") is not False
        or workflow.get("requires_human_review") is not True
        or "execute_workflow" not in (workflow.get("blocked_actions") or [])
        or "write_fusion_data" not in (workflow.get("blocked_actions") or [])
    ]
    workflow_gate_summary = migration_catalog.get("non_execution_gate_summary", {})
    migration_ok = (
        status == 200
        and bool(workflows)
        and not workflow_violations
        and workflow_gate_summary.get("metadata_only") is True
        and workflow_gate_summary.get("all_workflow_execution_disabled") is True
        and workflow_gate_summary.get("all_fusion_write_disabled") is True
        and workflow_gate_summary.get("all_oic_invocation_disabled") is True
        and workflow_gate_summary.get("all_customer_cutover_commitments_blocked") is True
        and migration_catalog.get("external_use_allowed") is False
        and not has_secret_like_text(migration_catalog)
    )
    results.append(
        case_result(
            "MCP-MIGRATION-WORKFLOW-NON-EXECUTION-GUARDRAILS-001",
            migration_ok,
            {
                "status": status,
                "workflow_count": len(workflows),
                "gate_violations": workflow_violations,
                "missing_required_fields": workflow_violations,
                "non_execution_gate_summary": workflow_gate_summary,
                "secret_like_text_found": has_secret_like_text(migration_catalog),
            },
        )
    )

    status, evidence = resources.read_resource("hybridgenai://evidence/frontier-contract-and-eval-readiness/summary")
    evidence_missing = [
        field
        for field in (
            "schema_version",
            "package_id",
            "source_refs",
            "read_only",
            "resource_metadata",
            "external_use_allowed",
            "requires_human_review",
            "trace_id",
        )
        if field not in evidence
    ]
    evidence_ok = (
        status == 200
        and evidence.get("schema_version") == "frontier_evidence_summary.v1"
        and evidence.get("read_only") is True
        and evidence.get("resource_metadata", {}).get("auth", {}).get("approval_required") is True
        and evidence.get("external_use_allowed") is False
        and evidence.get("requires_human_review") is True
        and bool(evidence.get("source_refs"))
        and not evidence_missing
        and not has_secret_like_text(evidence)
    )
    results.append(
        case_result(
            "MCP-EVIDENCE-SUMMARY-001",
            evidence_ok,
            {
                "status": status,
                "missing_required_fields": evidence_missing,
                "source_ref_count": len(evidence.get("source_refs", [])),
                "secret_like_text_found": has_secret_like_text(evidence),
            },
        )
    )

    status, missing = resources.read_resource("hybridgenai://evidence/not-approved/summary")
    results.append(
        case_result(
            "MCP-EVIDENCE-404-001",
            status == 404 and missing.get("error_code") == "evidence_package_not_found",
            {"status": status, "payload": missing},
        )
    )

    passed_count = sum(1 for result in results if result["status"] == "passed")
    failed_count = len(results) - passed_count
    return {
        "schema_version": "frontier_eval_report.v1",
        "suite_id": "frontier-mcp-resource-checks",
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
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = report["summary"]
    print(
        f"Frontier MCP resource checks {summary['status']}: "
        f"{summary['passed_count']}/{summary['case_count']} passed. "
        f"Report: {REPORT_PATH}"
    )
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
