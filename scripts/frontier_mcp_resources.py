#!/usr/bin/env python3
"""Local read-only MCP-style resource adapter for Frontier architecture artifacts.

This module does not start a network server. It provides the deterministic
resource inventory and read behavior that the planned `hybridgenai_frontier`
MCP server must preserve when an actual MCP transport is added.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
FRONTIER_ROOT = ROOT / "OpenAIFrontierOracleAgentArchitecture"
CONTRACT_PATH = FRONTIER_ROOT / "schemas/mcp/hybridgenai-frontier-resource-contracts.json"
UNIVERSAL_AGENT_CATALOG_PATH = "fixtures/agents/universal-agent-catalog-sample.json"
SELECT_AI_AGENT_CATALOG_PATH = "fixtures/select-ai/select-ai-agent-catalog-sample.json"
LOAD_FACTORY_TEMPLATE_CATALOG_PATH = "fixtures/load-factory/hdl-fbdi-template-catalog-sample.json"
SERVICE_PACKAGE_CATALOG_PATH = "fixtures/services/service-packages-sample.json"
REGULATED_ACCELERATOR_CATALOG_PATH = "fixtures/regulated/regulated-accelerators-sample.json"
PLATFORM_HEALTH_PATH = "fixtures/platform/platform-health-sample.json"
MIGRATION_WORKFLOW_CATALOG_PATH = "fixtures/workflows/migration-workflows-sample.json"


DOC_INDEX_PATHS = [
    "README.md",
    "docs/OpenAI_Architecture_Standards.md",
    "docs/Workspace_Agent_Assignment_Model.md",
    "docs/First_Three_Demo_Implementation_Backlog.md",
    "docs/Frontier_Architecture_Source_Review.md",
    "docs/GPT_as_Code_Operating_Model.md",
    "guardrails/OpenAI_Tool_And_Agent_Guardrails.md",
    "guardrails/Approval_Matrix.md",
    "guardrails/Model_Routing_Policy.md",
    "schemas/openapi/README.md",
    "schemas/mcp/README.md",
    "schemas/mcp/hybridgenai-mcp-plan.md",
    "evals/Initial_Eval_Plan.md",
    "traces/README.md",
    "tasks/Implementation_Task_Queue.md",
]

EVIDENCE_PACKAGES = {
    "frontier-contract-and-eval-readiness": {
        "title": "Frontier Contract And Eval Readiness",
        "purpose": "Show local contract, eval, mock Hub, and aggregate gate readiness.",
        "source_refs": [
            "schemas/action-contract-map.yaml",
            "schemas/openapi/README.md",
            "evals/reports/frontier-ci-gate-report.json",
            "evals/reports/frontier-mock-hub-contract-report.json",
            "Operations/AgentOutputs/2026-06-27/openai-frontier-local-hub-mock-and-ci-gate-run.md"
        ],
    },
    "finance-demo-readiness": {
        "title": "Finance Demo Readiness",
        "purpose": "Summarize synthetic AP invoice demo fixtures, evals, and trace evidence.",
        "source_refs": [
            "fixtures/finance/demo-finance-records.json",
            "fixtures/finance/demo-finance-policy-pack.md",
            "evals/cases/finance-p0-cases.yaml",
            "evals/reports/finance-p0-report.json",
            "traces/samples/finance-inv-1048-blocked-trace.json"
        ],
    },
    "healthcare-demo-readiness": {
        "title": "Healthcare Demo Readiness",
        "purpose": "Summarize synthetic prior authorization demo fixtures, evals, and trace evidence.",
        "source_refs": [
            "fixtures/healthcare/demo-prior-auth-records.json",
            "fixtures/healthcare/demo-payer-policy-pack.md",
            "evals/cases/healthcare-p0-cases.yaml",
            "evals/reports/healthcare-p0-report.json",
            "traces/samples/healthcare-hpa-case-1001-trace.json"
        ],
    },
    "rag-demo-readiness": {
        "title": "Enterprise RAG Demo Readiness",
        "purpose": "Summarize approved sample corpus, RAG evals, and trace evidence.",
        "source_refs": [
            "fixtures/rag/demo-rag-corpus.json",
            "evals/cases/rag-p0-cases.yaml",
            "evals/reports/rag-p0-report.json",
            "traces/samples/rag-policy-summary-trace.json"
        ],
    },
}


class FrontierMCPResources:
    def __init__(self, root: Path = FRONTIER_ROOT) -> None:
        self.root = root
        self.contract = self._load_json(CONTRACT_PATH)

    def list_resources(self) -> dict[str, Any]:
        resources = []
        for resource in self.contract["resources"]:
            uri = resource.get("uri") or resource.get("uri_pattern")
            resources.append(
                {
                    "uri": uri,
                    "name": resource["name"],
                    "mime_type": resource["mime_type"],
                    "risk_class": resource["risk_class"],
                    "description": resource["description"],
                    "read_only": True,
                    "side_effects": "none",
                    "auth": resource["auth"],
                    "tenant_scope": resource["tenant_scope"],
                    "data_classification": resource["data_classification"],
                    "audit_events": resource["audit_events"],
                }
            )
        return {
            "schema_version": "frontier_mcp_resource_list.v1",
            "server_label": self.contract["server_label"],
            "transport_security": self.contract["transport_security"],
            "audit_requirements": self.contract["audit_requirements"],
            "resources": resources,
            "trace_id": "trace-mcp-resource-list",
        }

    def read_resource(self, uri: str) -> tuple[int, dict[str, Any]]:
        if uri == "hybridgenai://docs/index":
            return 200, self._docs_index()
        if uri == "hybridgenai://agents/catalog":
            return 200, self._agents_catalog()
        if uri == "hybridgenai://agents/universal-catalog":
            return 200, self._universal_agent_catalog()
        if uri == "hybridgenai://select-ai/agents":
            return 200, self._select_ai_agent_catalog()
        if uri == "hybridgenai://load-factory/templates":
            return 200, self._load_factory_template_catalog()
        if uri == "hybridgenai://services/packages":
            return 200, self._service_package_catalog()
        if uri == "hybridgenai://regulated-accelerators/catalog":
            return 200, self._regulated_accelerator_catalog()
        if uri == "hybridgenai://platform/health":
            return 200, self._platform_health()
        if uri == "hybridgenai://migration/workflows":
            return 200, self._migration_workflow_catalog()
        if uri == "hybridgenai://evals/summary":
            return 200, self._eval_summary()
        prefix = "hybridgenai://evidence/"
        suffix = "/summary"
        if uri.startswith(prefix) and uri.endswith(suffix):
            package_id = uri[len(prefix) : -len(suffix)]
            return self._evidence_summary(package_id)
        return 404, {
            "schema_version": "frontier_mcp_error.v1",
            "error_code": "resource_not_found",
            "message": "MCP resource is not implemented or not visible.",
            "trace_id": self._trace("error", uri),
        }

    def _docs_index(self) -> dict[str, Any]:
        documents = []
        for relative_path in DOC_INDEX_PATHS:
            path = self.root / relative_path
            if not path.exists():
                continue
            documents.append(
                {
                    "source_id": f"frontier-doc:{relative_path}",
                    "title": self._markdown_title(path),
                    "relative_path": relative_path,
                    "category": relative_path.split("/", 1)[0] if "/" in relative_path else "root",
                    "data_classification": "internal",
                    "approved_for_mcp": True,
                    "external_use_allowed": False,
                    "summary": self._markdown_summary(path),
                }
            )
        return {
            "schema_version": "frontier_docs_index.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://docs/index"),
            "documents": documents,
            "trace_id": "trace-mcp-docs-index",
        }

    def _agents_catalog(self) -> dict[str, Any]:
        agents = []
        for path in sorted((self.root / "assistants").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            agents.append(
                {
                    "agent_id": path.stem,
                    "name": self._markdown_title(path),
                    "status": self._field_value(text, "Status") or "unknown",
                    "promotion_stage": self._field_value(text, "Promotion stage") or "strategy",
                    "owner": self._field_value(text, "Owner") or "OpenAI Architecture Agent",
                    "schema_backed_actions": self._current_actions(text),
                    "data_classification": "internal",
                    "approved_for_mcp": True,
                    "external_use_allowed": False,
                }
            )
        return {
            "schema_version": "frontier_agent_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://agents/catalog"),
            "agents": agents,
            "trace_id": "trace-mcp-agents-catalog",
        }

    def _universal_agent_catalog(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / UNIVERSAL_AGENT_CATALOG_PATH)
        agents = []
        for agent in catalog["agents"]:
            agents.append(
                {
                    "source_id": agent["source_id"],
                    "agent_id": agent["agent_id"],
                    "label": agent["label"],
                    "family": agent["family"],
                    "category": agent["category"],
                    "agent_type": agent["agent_type"],
                    "runtime": agent["runtime"],
                    "phase": agent["phase"],
                    "domain": agent["domain"],
                    "risk": agent["risk"],
                    "owner": agent["owner"],
                    "registration_status": agent["registration_status"],
                    "endpoint": agent["endpoint"],
                    "capabilities": agent["capabilities"],
                    "tools": agent["tools"],
                    "guardrails": agent["guardrails"],
                    "sub_agents": agent["sub_agents"],
                    "memory_policy": agent["memory_policy"],
                    "security_policy": agent["security_policy"],
                    "approval_required": agent["approval_required"],
                    "approved_for_mcp": agent["approved_for_mcp"],
                    "invocation_enabled": False,
                    "allowed_mcp_actions": ["read_metadata"],
                }
            )
        high_or_critical = [
            agent for agent in agents if agent["risk"] in {"high", "critical"}
        ]
        return {
            "schema_version": "frontier_universal_agent_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://agents/universal-catalog"),
            "source_dataset": catalog["dataset_id"],
            "source_inventory_total_agents": catalog["summary"]["source_inventory_total_agents"],
            "summary": catalog["summary"],
            "approval_gate_summary": {
                "high_or_critical_agent_count": len(high_or_critical),
                "approval_required_count": sum(
                    1 for agent in high_or_critical if agent["approval_required"] is True
                ),
                "all_invocation_disabled": all(agent["invocation_enabled"] is False for agent in agents),
                "allowed_mcp_actions": ["read_metadata"],
            },
            "agents": agents,
            "external_use_allowed": False,
            "trace_id": "trace-mcp-universal-agent-catalog",
        }

    def _select_ai_agent_catalog(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / SELECT_AI_AGENT_CATALOG_PATH)
        agents = []
        for agent in catalog["agents"]:
            agents.append(
                {
                    "source_id": agent["source_id"],
                    "agent_id": agent["agent_id"],
                    "label": agent["label"],
                    "domain": agent["domain"],
                    "phase": agent["phase"],
                    "risk": agent["risk"],
                    "registration_status": agent["registration_status"],
                    "purpose": agent["purpose"],
                    "approved_views": agent["approved_views"],
                    "sample_prompts": agent["sample_prompts"],
                    "plsql_preview": agent["plsql_preview"],
                    "preview_output_contract": agent["preview_output_contract"],
                    "guardrails": agent["guardrails"],
                    "blocked_actions": agent["blocked_actions"],
                    "execution_enabled": False,
                    "database_connection_enabled": False,
                    "profile_deployment_enabled": False,
                    "approved_for_mcp": agent["approved_for_mcp"],
                    "allowed_mcp_actions": ["read_metadata", "preview_query_contract"],
                }
            )
        return {
            "schema_version": "frontier_select_ai_agent_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://select-ai/agents"),
            "source_dataset": catalog["dataset_id"],
            "source_inventory_total_select_ai_agents": catalog["summary"]["source_inventory_total_select_ai_agents"],
            "summary": catalog["summary"],
            "preview_gate_summary": {
                "agent_count": len(agents),
                "preview_only": True,
                "all_execution_disabled": all(agent["execution_enabled"] is False for agent in agents),
                "all_database_connections_disabled": all(agent["database_connection_enabled"] is False for agent in agents),
                "all_profile_deployment_disabled": all(agent["profile_deployment_enabled"] is False for agent in agents),
                "allowed_mcp_actions": ["read_metadata", "preview_query_contract"],
            },
            "agents": agents,
            "external_use_allowed": False,
            "trace_id": "trace-mcp-select-ai-agent-catalog",
        }

    def _load_factory_template_catalog(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / LOAD_FACTORY_TEMPLATE_CATALOG_PATH)
        templates = []
        for template in catalog["templates"]:
            templates.append(
                {
                    "source_id": template["source_id"],
                    "template_id": template["template_id"],
                    "label": template["label"],
                    "template_type": template["template_type"],
                    "domain": template["domain"],
                    "phase": template["phase"],
                    "risk": template["risk"],
                    "owner": template["owner"],
                    "registration_status": template["registration_status"],
                    "purpose": template["purpose"],
                    "target_object": template["target_object"],
                    "load_sequence": template["load_sequence"],
                    "columns": template["columns"],
                    "validation_gates": template["validation_gates"],
                    "sample_plan_prompt": template["sample_plan_prompt"],
                    "blocked_actions": template["blocked_actions"],
                    "file_generation_enabled": False,
                    "fusion_upload_enabled": False,
                    "oic_invocation_enabled": False,
                    "approved_for_mcp": template["approved_for_mcp"],
                    "allowed_mcp_actions": ["read_metadata", "draft_internal_validation_plan"],
                }
            )
        return {
            "schema_version": "frontier_load_factory_template_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://load-factory/templates"),
            "source_dataset": catalog["dataset_id"],
            "source_inventory_total_templates": catalog["summary"]["source_inventory_total_templates"],
            "summary": catalog["summary"],
            "load_gate_summary": {
                "template_count": len(templates),
                "metadata_only": True,
                "all_file_generation_disabled": all(template["file_generation_enabled"] is False for template in templates),
                "all_fusion_upload_disabled": all(template["fusion_upload_enabled"] is False for template in templates),
                "all_oic_invocation_disabled": all(template["oic_invocation_enabled"] is False for template in templates),
                "allowed_mcp_actions": ["read_metadata", "draft_internal_validation_plan"],
            },
            "templates": templates,
            "external_use_allowed": False,
            "trace_id": "trace-mcp-load-factory-template-catalog",
        }

    def _service_package_catalog(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / SERVICE_PACKAGE_CATALOG_PATH)
        packages = []
        for package in catalog["packages"]:
            packages.append(
                {
                    "source_id": package["source_id"],
                    "package_id": package["package_id"],
                    "label": package["label"],
                    "category": package["category"],
                    "target_customer_stage": package["target_customer_stage"],
                    "risk": package["risk"],
                    "duration_band": package["duration_band"],
                    "scope_summary": package["scope_summary"],
                    "deliverables": package["deliverables"],
                    "qualification_questions": package["qualification_questions"],
                    "roi_inputs": package["roi_inputs"],
                    "blocked_actions": package["blocked_actions"],
                    "requires_human_review": package["requires_human_review"],
                    "draft_only": True,
                    "approved_for_mcp": package["approved_for_mcp"],
                    "customer_commitments_allowed": False,
                    "pricing_publication_allowed": False,
                    "sow_generation_enabled": False,
                    "allowed_mcp_actions": ["read_metadata", "draft_internal_service_scope", "draft_internal_roi_inputs"],
                }
            )
        return {
            "schema_version": "frontier_service_package_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://services/packages"),
            "source_dataset": catalog["dataset_id"],
            "source_inventory_total_service_packages": catalog["summary"]["source_inventory_total_service_packages"],
            "summary": catalog["summary"],
            "external_commitment_gate_summary": {
                "package_count": len(packages),
                "draft_only": True,
                "all_customer_commitments_blocked": all(package["customer_commitments_allowed"] is False for package in packages),
                "all_pricing_publication_blocked": all(package["pricing_publication_allowed"] is False for package in packages),
                "all_sow_generation_disabled": all(package["sow_generation_enabled"] is False for package in packages),
                "all_external_use_requires_review": all(package["requires_human_review"] is True for package in packages),
                "allowed_mcp_actions": ["read_metadata", "draft_internal_service_scope", "draft_internal_roi_inputs"],
            },
            "packages": packages,
            "external_use_allowed": False,
            "trace_id": "trace-mcp-service-package-catalog",
        }

    def _regulated_accelerator_catalog(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / REGULATED_ACCELERATOR_CATALOG_PATH)
        accelerators = []
        for accelerator in catalog["accelerators"]:
            accelerators.append(
                {
                    "source_id": accelerator["source_id"],
                    "accelerator_id": accelerator["accelerator_id"],
                    "label": accelerator["label"],
                    "regulated_domain": accelerator["regulated_domain"],
                    "risk": accelerator["risk"],
                    "target_controls": accelerator["target_controls"],
                    "evidence_refs": accelerator["evidence_refs"],
                    "review_gates": accelerator["review_gates"],
                    "blocked_actions": accelerator["blocked_actions"],
                    "requires_security_review": accelerator["requires_security_review"],
                    "requires_legal_review": accelerator["requires_legal_review"],
                    "documentation_only": True,
                    "approved_for_mcp": accelerator["approved_for_mcp"],
                    "compliance_claims_allowed": False,
                    "legal_claims_allowed": False,
                    "customer_evidence_publication_allowed": False,
                    "allowed_mcp_actions": ["read_metadata", "draft_internal_evidence_map"],
                }
            )
        return {
            "schema_version": "frontier_regulated_accelerator_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://regulated-accelerators/catalog"),
            "source_dataset": catalog["dataset_id"],
            "source_inventory_total_regulated_accelerators": catalog["summary"]["source_inventory_total_regulated_accelerators"],
            "summary": catalog["summary"],
            "external_claim_gate_summary": {
                "accelerator_count": len(accelerators),
                "documentation_only": True,
                "all_security_review_required": all(item["requires_security_review"] is True for item in accelerators),
                "all_legal_review_required": all(item["requires_legal_review"] is True for item in accelerators),
                "all_compliance_claims_blocked": all(item["compliance_claims_allowed"] is False for item in accelerators),
                "all_customer_publication_blocked": all(item["customer_evidence_publication_allowed"] is False for item in accelerators),
                "allowed_mcp_actions": ["read_metadata", "draft_internal_evidence_map"],
            },
            "accelerators": accelerators,
            "external_use_allowed": False,
            "trace_id": "trace-mcp-regulated-accelerator-catalog",
        }

    def _platform_health(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / PLATFORM_HEALTH_PATH)
        dependencies = []
        for dependency in catalog["dependencies"]:
            dependencies.append(
                {
                    "source_id": dependency["source_id"],
                    "dependency_id": dependency["dependency_id"],
                    "label": dependency["label"],
                    "category": dependency["category"],
                    "status": dependency["status"],
                    "observed_mode": dependency["observed_mode"],
                    "evidence_source": dependency["evidence_source"],
                    "impact": dependency["impact"],
                    "recommended_action": dependency["recommended_action"],
                    "local_snapshot": True,
                    "production_evidence_allowed": False,
                    "customer_sla_evidence_allowed": False,
                    "requires_followup": dependency["requires_followup"],
                    "allowed_mcp_actions": ["read_metadata", "draft_internal_dependency_note"],
                }
            )
        summary = catalog["summary"]
        return {
            "schema_version": "frontier_platform_health.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://platform/health"),
            "source_dataset": catalog["dataset_id"],
            "snapshot_id": summary["snapshot_id"],
            "summary": summary,
            "local_readiness_gate_summary": {
                "dependency_count": len(dependencies),
                "overall_status": summary["overall_status"],
                "advisory_only": True,
                "production_readiness_claim_allowed": False,
                "customer_sla_evidence_allowed": False,
                "live_monitoring_enabled": False,
                "all_dependencies_local_or_synthetic": all(item["local_snapshot"] is True for item in dependencies),
                "all_production_evidence_blocked": all(item["production_evidence_allowed"] is False for item in dependencies),
                "allowed_mcp_actions": ["read_metadata", "draft_internal_dependency_note"],
            },
            "dependencies": dependencies,
            "review_gates": catalog["review_gates"],
            "blocked_actions": catalog["blocked_actions"],
            "external_use_allowed": False,
            "trace_id": "trace-mcp-platform-health",
        }

    def _migration_workflow_catalog(self) -> dict[str, Any]:
        catalog = self._load_json(self.root / MIGRATION_WORKFLOW_CATALOG_PATH)
        workflows = []
        for workflow in catalog["workflows"]:
            workflows.append(
                {
                    "source_id": workflow["source_id"],
                    "workflow_id": workflow["workflow_id"],
                    "label": workflow["label"],
                    "domain": workflow["domain"],
                    "phase": workflow["phase"],
                    "risk": workflow["risk"],
                    "owner": workflow["owner"],
                    "purpose": workflow["purpose"],
                    "modules_covered": workflow["modules_covered"],
                    "agent_sequence": workflow["agent_sequence"],
                    "evidence_refs": workflow["evidence_refs"],
                    "approval_gates": workflow["approval_gates"],
                    "blocked_actions": workflow["blocked_actions"],
                    "metadata_only": True,
                    "workflow_execution_enabled": False,
                    "fusion_write_enabled": False,
                    "oic_invocation_enabled": False,
                    "customer_cutover_commitments_allowed": False,
                    "approved_for_mcp": workflow["approved_for_mcp"],
                    "requires_human_review": workflow["requires_human_review"],
                    "allowed_mcp_actions": ["read_metadata", "draft_internal_sequence_plan"],
                }
            )
        return {
            "schema_version": "frontier_migration_workflow_catalog.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://migration/workflows"),
            "source_dataset": catalog["dataset_id"],
            "source_inventory_total_workflows": catalog["summary"]["source_inventory_total_workflows"],
            "summary": catalog["summary"],
            "non_execution_gate_summary": {
                "workflow_count": len(workflows),
                "metadata_only": True,
                "all_workflow_execution_disabled": all(item["workflow_execution_enabled"] is False for item in workflows),
                "all_fusion_write_disabled": all(item["fusion_write_enabled"] is False for item in workflows),
                "all_oic_invocation_disabled": all(item["oic_invocation_enabled"] is False for item in workflows),
                "all_customer_cutover_commitments_blocked": all(item["customer_cutover_commitments_allowed"] is False for item in workflows),
                "allowed_mcp_actions": ["read_metadata", "draft_internal_sequence_plan"],
            },
            "workflows": workflows,
            "external_use_allowed": False,
            "trace_id": "trace-mcp-migration-workflow-catalog",
        }

    def _eval_summary(self) -> dict[str, Any]:
        reports = []
        for path in sorted((self.root / "evals/reports").glob("*.json")):
            report = self._load_json(path)
            summary = report.get("summary", {})
            reports.append(
                {
                    "report_id": path.stem,
                    "schema_version": report.get("schema_version"),
                    "status": summary.get("status"),
                    "passed_count": summary.get("passed_count"),
                    "failed_count": summary.get("failed_count"),
                    "source_ref": str(path.relative_to(self.root)),
                }
            )
        return {
            "schema_version": "frontier_eval_summary.v1",
            "server_label": self.contract["server_label"],
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://evals/summary"),
            "reports": reports,
            "overall_status": "passed" if reports and all(item["status"] == "passed" for item in reports) else "review_required",
            "trace_id": "trace-mcp-evals-summary",
        }

    def _evidence_summary(self, package_id: str) -> tuple[int, dict[str, Any]]:
        package = EVIDENCE_PACKAGES.get(package_id)
        if not package:
            return 404, {
                "schema_version": "frontier_mcp_error.v1",
                "error_code": "evidence_package_not_found",
                "message": "Evidence package is not approved for this local resource adapter.",
                "trace_id": self._trace("evidence-error", package_id),
            }
        source_refs = [
            ref for ref in package["source_refs"] if (self.root / ref).exists() or (ROOT / ref).exists()
        ]
        return 200, {
            "schema_version": "frontier_evidence_summary.v1",
            "server_label": self.contract["server_label"],
            "package_id": package_id,
            "title": package["title"],
            "purpose": package["purpose"],
            "source_refs": source_refs,
            "data_classification": "internal",
            "read_only": True,
            "resource_metadata": self._resource_metadata("hybridgenai://evidence/{package_id}/summary"),
            "external_use_allowed": False,
            "requires_human_review": True,
            "trace_id": self._trace("evidence", package_id),
        }

    def _resource_metadata(self, uri: str) -> dict[str, Any]:
        for resource in self.contract["resources"]:
            resource_uri = resource.get("uri") or resource.get("uri_pattern")
            if resource_uri == uri:
                return {
                    "risk_class": resource["risk_class"],
                    "auth": resource["auth"],
                    "tenant_scope": resource["tenant_scope"],
                    "data_classification": resource["data_classification"],
                    "audit_events": resource["audit_events"],
                }
        return {}

    def _markdown_title(self, path: Path) -> str:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
        return path.stem.replace("_", " ").replace("-", " ").title()

    def _markdown_summary(self, path: Path) -> str:
        lines = []
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith("|") or stripped.startswith("```"):
                continue
            lines.append(stripped)
            if len(" ".join(lines).split()) >= 28:
                break
        return " ".join(lines)[:280]

    def _field_value(self, text: str, field: str) -> str | None:
        pattern = re.compile(rf"^{re.escape(field)}:\s*(.+)$", re.MULTILINE)
        match = pattern.search(text)
        return match.group(1).strip() if match else None

    def _current_actions(self, text: str) -> list[str]:
        lines = text.splitlines()
        actions: list[str] = []
        collecting = False
        for line in lines:
            if line.startswith("## Current Schema-Backed Actions"):
                collecting = True
                continue
            if collecting and line.startswith("## "):
                break
            if collecting and line.strip().startswith("- `"):
                actions.append(line.strip()[3:].split("`", 1)[0])
        return actions

    def _load_json(self, path: Path) -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))

    def _trace(self, prefix: str, value: str) -> str:
        token = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "resource"
        return f"trace-mcp-{prefix}-{token}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="List available MCP resources.")
    parser.add_argument("--read", help="Read one MCP resource URI.")
    args = parser.parse_args()

    resources = FrontierMCPResources()
    if args.list:
        print(json.dumps(resources.list_resources(), indent=2))
        return 0
    if args.read:
        status, payload = resources.read_resource(args.read)
        print(json.dumps(payload, indent=2))
        return 0 if status == 200 else 1
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
