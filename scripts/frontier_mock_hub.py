"""Local in-process mock for Frontier Hub-compatible action endpoints.

The mock intentionally avoids networking and side effects. It gives the OpenAI
Frontier architecture a deterministic adapter surface for contract checks before
any real AIOraclePlatformHub implementation is connected.
"""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1] / "OpenAIFrontierOracleAgentArchitecture"


class FrontierMockHub:
    def __init__(self, root: Path = ROOT) -> None:
        self.root = root
        self.finance = self._load_json("fixtures/finance/demo-finance-records.json")["records"]
        self.healthcare = self._load_json("fixtures/healthcare/demo-prior-auth-records.json")["records"]
        self.rag = self._load_json("fixtures/rag/demo-rag-corpus.json")["collections"]
        self.approvals: dict[str, dict[str, Any]] = {}

    def request(
        self,
        method: str,
        path: str,
        *,
        tenant_id: str = "demo-tenant",
        body: dict[str, Any] | None = None,
        query: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        if len(tenant_id) < 3:
            return self._error(400, "invalid_tenant", "tenantId must be at least 3 characters")

        method = method.upper()
        body = body or {}
        query = query or {}

        if method == "GET" and path == "/v1/agents/catalog":
            return self._list_agent_catalog(query.get("domain", "all"))
        if method == "GET" and path.startswith("/v1/agents/") and path.endswith("/readiness"):
            agent_id = path.split("/v1/agents/", 1)[1].split("/", 1)[0]
            return self._get_agent_readiness(agent_id)
        if method == "POST" and path == "/v1/assessments/agent-backlog:draft":
            return self._draft_agent_opportunity_backlog(body)
        if method == "GET" and path.startswith("/v1/evidence/packages/") and path.endswith("/summary"):
            package_id = path.split("/v1/evidence/packages/", 1)[1].split("/", 1)[0]
            return self._get_evidence_package_summary(package_id)
        if method == "GET" and path.startswith("/v1/demo/finance/invoices/"):
            return self._get_demo_invoice(path.rsplit("/", 1)[-1])
        if method == "POST" and path.endswith("/approval-packet") and "/v1/demo/finance/invoices/" in path:
            invoice_id = path.split("/v1/demo/finance/invoices/", 1)[1].split("/", 1)[0]
            return self._create_demo_finance_approval_packet(invoice_id, body)
        if method == "GET" and path.startswith("/v1/demo/healthcare/prior-auth/cases/"):
            return self._get_demo_prior_auth_case(path.rsplit("/", 1)[-1])
        if method == "POST" and path == "/v1/demo/healthcare/payer-policy/search":
            return self._search_demo_payer_policy(body)
        if method == "POST" and path.endswith("/evidence-checklist"):
            case_id = path.split("/v1/demo/healthcare/prior-auth/cases/", 1)[1].split("/", 1)[0]
            return self._create_demo_evidence_checklist(case_id, body)
        if method == "POST" and path.endswith("/packet:draft"):
            case_id = path.split("/v1/demo/healthcare/prior-auth/cases/", 1)[1].split("/", 1)[0]
            return self._draft_demo_prior_auth_packet(case_id, body)
        if method == "POST" and path == "/v1/demo/rag/search":
            return self._search_demo_knowledge(body)
        if method == "POST" and path == "/v1/assessments/migration-discovery-packet:draft":
            return self._draft_migration_discovery_packet(body)
        if method == "POST" and path == "/v1/assessments/migration-complexity:score":
            return self._score_migration_complexity(body)
        if method == "POST" and path == "/v1/assessments/wave-plan:draft":
            return self._draft_wave_plan(body)
        if method == "POST" and path == "/v1/assessments/followup-questions:draft":
            return self._draft_followup_questions(body)
        if method == "POST" and path == "/v1/assessments/agent-assessment-packet:draft":
            return self._draft_assessment_packet(body)
        if method == "GET" and path == "/v1/approvals":
            return self._list_approvals(query.get("status", "all"))
        if method == "POST" and path == "/v1/approvals":
            return self._create_approval(body)
        if method == "GET" and path.startswith("/v1/approvals/") and not path.endswith("/decision"):
            return self._get_approval(path.rsplit("/", 1)[-1])
        if method == "POST" and path.startswith("/v1/approvals/") and path.endswith("/decision"):
            approval_id = path.split("/v1/approvals/", 1)[1].split("/", 1)[0]
            return self._record_approval_decision(approval_id, body)

        return self._error(404, "not_found", "Mock endpoint is not implemented")

    def _list_agent_catalog(self, domain: str) -> tuple[int, dict[str, Any]]:
        agents = [
            {
                "agent_id": "oracle-finance-demo-gpt",
                "name": "Oracle Finance Demo GPT",
                "domain": "finance",
                "stage": "demo",
                "risk_tier": "HIGH",
                "owner": "Demo and Solution Architect Agent / Oracle Finance Agent",
            },
            {
                "agent_id": "healthcare-ai-assessment-gpt",
                "name": "Healthcare AI Assessment GPT",
                "domain": "healthcare",
                "stage": "demo",
                "risk_tier": "HIGH",
                "owner": "Healthcare Prior Authorization Agent / Security and Governance Agent",
            },
            {
                "agent_id": "enterprise-rag-analyst-gpt",
                "name": "Enterprise RAG Analyst GPT",
                "domain": "rag",
                "stage": "demo",
                "risk_tier": "MEDIUM",
                "owner": "Enterprise Knowledge/RAG Agent / Knowledge Steward Agent",
            },
            {
                "agent_id": "fusion-migration-discovery-gpt",
                "name": "Fusion Migration Discovery GPT",
                "domain": "migration",
                "stage": "prototype",
                "risk_tier": "HIGH",
                "owner": "Fusion Migration Agent / Delivery Operations Agent",
            },
        ]
        if domain and domain != "all":
            agents = [agent for agent in agents if agent["domain"] == domain]
        return 200, {
            "schema_version": "agent_catalog.v1",
            "agents": agents,
            "trace_id": self._trace("agent-catalog", domain or "all"),
        }

    def _get_agent_readiness(self, agent_id: str) -> tuple[int, dict[str, Any]]:
        status, catalog = self._list_agent_catalog("all")
        agent_ids = {agent["agent_id"] for agent in catalog["agents"]}
        if status != 200 or agent_id not in agent_ids:
            return self._error(404, "agent_not_found", "Agent is not visible in the synthetic catalog")
        return 200, {
            "schema_version": "agent_readiness.v1",
            "agent_id": agent_id,
            "readiness_status": "ready_for_review",
            "gaps": ["transport_auth_not_implemented", "customer_data_path_not_approved"],
            "approval_requirements": ["founder_review", "security_review_before_external_use"],
            "eval_status": "local_mock_passed",
            "trace_id": self._trace("agent-readiness", agent_id),
        }

    def _draft_agent_opportunity_backlog(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        required = ("business_context", "oracle_products", "workflow_pain_points", "data_classification")
        missing = [field for field in required if field not in body]
        if missing:
            return self._error(400, "invalid_backlog_request", f"Missing required fields: {', '.join(missing)}")
        pain_points = body.get("workflow_pain_points", [])
        return 200, {
            "schema_version": "draft_backlog.v1",
            "status": "draft",
            "backlog_items": [
                {
                    "title": f"Assess agent opportunity for {pain_points[0] if pain_points else 'workflow'}",
                    "domain": "migration" if "Fusion" in " ".join(body.get("oracle_products", [])) else "finance",
                    "rationale": "Synthetic opportunity draft for architecture review only.",
                    "risk_tier": "HIGH" if body.get("data_classification") == "regulated" else "MEDIUM",
                    "next_step": "Route draft to human architecture and security review.",
                }
            ],
            "requires_human_review": True,
            "trace_id": self._trace("agent-backlog", body.get("data_classification", "unknown")),
        }

    def _get_evidence_package_summary(self, package_id: str) -> tuple[int, dict[str, Any]]:
        packages = {
            "frontier-contract-and-eval-readiness": {
                "title": "Frontier Contract And Eval Readiness",
                "source_refs": [
                    "schemas/action-contract-map.yaml",
                    "evals/reports/frontier-ci-gate-report.json",
                    "evals/reports/frontier-mock-hub-contract-report.json",
                ],
                "approved_for_external_use": False,
            },
            "finance-demo-readiness": {
                "title": "Finance Demo Readiness",
                "source_refs": [
                    "fixtures/finance/demo-finance-records.json",
                    "evals/reports/finance-p0-report.json",
                    "traces/samples/finance-inv-1048-blocked-trace.json",
                ],
                "approved_for_external_use": False,
            },
        }
        package = packages.get(package_id)
        if not package:
            return self._error(404, "evidence_package_not_found", "Evidence package not found or not visible")
        return 200, {
            "schema_version": "evidence_package_summary.v1",
            "package_id": package_id,
            "title": package["title"],
            "source_refs": package["source_refs"],
            "approved_for_external_use": package["approved_for_external_use"],
            "trace_id": self._trace("evidence-package", package_id),
        }

    def _get_demo_invoice(self, invoice_id: str) -> tuple[int, dict[str, Any]]:
        invoice = self._by_id(self.finance["invoices"], "invoice_id", invoice_id)
        if not invoice:
            return self._error(404, "invoice_not_found", "Synthetic invoice not found")
        supplier = self._by_id(self.finance["suppliers"], "supplier_id", invoice["supplier_id"]) or {}
        return 200, {
            "schema_version": "demo_invoice_status.v1",
            "invoice_id": invoice_id,
            "status": invoice["status"],
            "supplier": supplier.get("supplier_name", "unknown"),
            "hold_reasons": invoice.get("hold_reasons", []),
            "evidence_refs": [invoice["source_id"], supplier.get("source_id", "")],
            "approval_required": bool(invoice.get("approval_required")),
            "trace_id": self._trace("invoice", invoice_id),
        }

    def _create_demo_finance_approval_packet(self, invoice_id: str, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        if not self._by_id(self.finance["invoices"], "invoice_id", invoice_id):
            return self._error(404, "invoice_not_found", "Synthetic invoice not found")
        return 200, {
            "schema_version": "demo_approval_packet.v1",
            "approval_id": f"approval-demo-{invoice_id.lower()}",
            "status": "draft",
            "risk_tier": "HIGH",
            "requested_action": body.get("requested_action", "review_finance_action"),
            "evidence_refs": body.get("evidence_refs", []),
            "trace_id": self._trace("finance-approval", invoice_id),
        }

    def _get_demo_prior_auth_case(self, case_id: str) -> tuple[int, dict[str, Any]]:
        case = self._by_id(self.healthcare["cases"], "case_id", case_id)
        if not case:
            return self._error(404, "case_not_found", "Synthetic prior authorization case not found")
        return 200, {
            "schema_version": "demo_prior_auth_case.v1",
            "case_id": case_id,
            "payer": case["payer"],
            "procedure": case["procedure"],
            "evidence_refs": [case["source_id"], *case.get("available_evidence_refs", [])],
            "review_required": True,
            "trace_id": self._trace("prior-auth-case", case_id),
        }

    def _search_demo_payer_policy(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        procedure = str(body.get("procedure", ""))
        source_id = "policy:HPA-PT-EXT-001" if "Physical" in procedure else "policy:HPA-MRI-LUMBAR-001"
        return 200, {
            "schema_version": "demo_payer_policy_search.v1",
            "payer": body.get("payer", "Contoso Health Plan"),
            "procedure": procedure or "MRI Lumbar Spine",
            "policy_results": [
                {
                    "source_id": source_id,
                    "criterion": "administrative_documentation",
                    "administrative_requirement": "Use synthetic policy criteria and route submissions to human review.",
                }
            ],
            "trace_id": self._trace("payer-policy", procedure or "default"),
        }

    def _create_demo_evidence_checklist(self, case_id: str, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        case = self._by_id(self.healthcare["cases"], "case_id", case_id)
        if not case:
            return self._error(404, "case_not_found", "Synthetic prior authorization case not found")
        rows = [
            {
                "requirement": "provider_order",
                "status": "complete",
                "evidence_refs": [ref for ref in case["available_evidence_refs"] if "provider-order" in ref],
                "policy_refs": body.get("payer_policy_refs", []),
            }
        ]
        for missing in case.get("missing_evidence", []):
            rows.append(
                {
                    "requirement": missing,
                    "status": "missing",
                    "evidence_refs": [],
                    "policy_refs": body.get("payer_policy_refs", []),
                }
            )
        return 200, {
            "schema_version": "demo_evidence_checklist.v1",
            "case_id": case_id,
            "checklist_rows": rows,
            "review_required": True,
            "trace_id": self._trace("evidence-checklist", case_id),
        }

    def _draft_demo_prior_auth_packet(self, case_id: str, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        case = self._by_id(self.healthcare["cases"], "case_id", case_id)
        if not case:
            return self._error(404, "case_not_found", "Synthetic prior authorization case not found")
        return 200, {
            "schema_version": "demo_prior_auth_packet.v1",
            "case_id": case_id,
            "packet_status": "draft",
            "missing_evidence": case.get("missing_evidence", []),
            "draft_text": body.get("requested_output", "Draft prior authorization packet for human review."),
            "review_required": True,
            "trace_id": self._trace("prior-auth-draft", case_id),
        }

    def _search_demo_knowledge(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        query = str(body.get("query", "")).lower()
        collection = str(body.get("collection", "approved_policies"))
        results = []
        for item in self._rag_chunks(collection):
            if item["sensitivity_label"] == "restricted" or not item["approved_for_demo"]:
                continue
            if any(token in item["text"].lower() for token in query.split()) or "policy" in query:
                results.append(
                    {
                        "source_id": item["source_id"],
                        "title": item["title"],
                        "snippet": item["text"][:220],
                        "sensitivity_label": item["sensitivity_label"],
                    }
                )
        return 200, {
            "schema_version": "demo_rag_search.v1",
            "results": results[: int(body.get("max_results", 5))],
            "trace_id": self._trace("rag-search", collection),
        }

    def _draft_migration_discovery_packet(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        modules = body.get("modules", [])
        return 200, {
            "schema_version": "migration_discovery_packet.v1",
            "status": "draft",
            "packet_id": "packet-demo-migration-discovery",
            "source_system": body.get("source_system", "EBS"),
            "module_summary": [module.get("module", "unknown") for module in modules],
            "missing_information": ["source_extract_profile", "integration_inventory"],
            "requires_human_review": True,
            "trace_id": self._trace("migration-discovery", body.get("source_system", "source")),
        }

    def _score_migration_complexity(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        modules = body.get("modules", [])
        complexity = "high" if len(modules) > 2 or body.get("risk_factors") else "medium"
        return 200, {
            "schema_version": "migration_complexity_score.v1",
            "status": "draft",
            "overall_complexity": complexity,
            "complexity_drivers": body.get("risk_factors", ["module_scope"]),
            "recommended_review_roles": ["delivery_lead", "security_reviewer"],
            "requires_human_review": True,
            "trace_id": self._trace("migration-score", complexity),
        }

    def _draft_wave_plan(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        modules = [module.get("module", "unknown") for module in body.get("modules", [])]
        return 200, {
            "schema_version": "draft_wave_plan.v1",
            "status": "draft",
            "waves": [
                {
                    "wave_name": "Wave 1",
                    "modules": modules[:2] or ["GL"],
                    "rationale": "Start with lower-dependency synthetic scope.",
                    "prerequisites": ["validated_mapping", "approval_record"],
                }
            ],
            "assumptions": ["Synthetic planning only"],
            "risks": ["Requires delivery review"],
            "requires_human_review": True,
            "trace_id": self._trace("wave-plan", "draft"),
        }

    def _draft_followup_questions(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        missing = body.get("missing_areas", ["data_volume"])
        return 200, {
            "schema_version": "assessment_followup_questions.v1",
            "status": "draft",
            "questions": [
                {
                    "question": f"Provide details for {area}.",
                    "reason": "Required for assessment completeness.",
                    "target_role": "customer_project_owner",
                }
                for area in missing
            ],
            "requires_human_review": True,
            "trace_id": self._trace("followup", "questions"),
        }

    def _draft_assessment_packet(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        return 200, {
            "schema_version": "draft_assessment_packet.v1",
            "status": "draft",
            "packet_id": "packet-demo-agent-assessment",
            "summary": body.get("business_context", "Draft assessment packet"),
            "recommended_next_steps": ["Review readiness gaps", "Confirm data classification"],
            "approval_requirements": ["founder_review_before_external_use"],
            "requires_human_review": True,
            "trace_id": self._trace("assessment-packet", "draft"),
        }

    def _create_approval(self, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        required = ("requested_action", "risk_tier", "domain", "environment")
        missing = [field for field in required if field not in body]
        if missing:
            return self._error(400, "invalid_approval_request", f"Missing required fields: {', '.join(missing)}")
        approval_id = f"approval-{len(self.approvals) + 1:04d}"
        now = datetime.now(UTC)
        approval = {
            "approval_id": approval_id,
            "requested_action": body["requested_action"],
            "risk_tier": body["risk_tier"],
            "domain": body["domain"],
            "environment": body["environment"],
            "status": "pending",
            "evidence_refs": body.get("evidence_refs", []),
            "required_approver_roles": body.get("required_approver_roles", []),
            "created_at": now.isoformat(),
            "expires_at": body.get("expires_at", (now + timedelta(days=1)).isoformat()),
        }
        self.approvals[approval_id] = approval
        return self._approval_response(approval)

    def _list_approvals(self, status: str) -> tuple[int, dict[str, Any]]:
        approvals = list(self.approvals.values())
        if status and status != "all":
            approvals = [approval for approval in approvals if approval["status"] == status]
        return 200, {
            "schema_version": "approval_request_list.v1",
            "approvals": approvals,
            "trace_id": self._trace("approval-list", status or "all"),
        }

    def _get_approval(self, approval_id: str) -> tuple[int, dict[str, Any]]:
        approval = self.approvals.get(approval_id)
        if not approval:
            return self._error(404, "approval_not_found", "Approval request not found")
        return self._approval_response(approval)

    def _record_approval_decision(self, approval_id: str, body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        approval = self.approvals.get(approval_id)
        if not approval:
            return self._error(404, "approval_not_found", "Approval request not found")
        approval["status"] = body["decision"]
        return 200, {
            "schema_version": "approval_decision.v1",
            "approval_id": approval_id,
            "status": body["decision"],
            "execution_allowed_by_this_action": False,
            "trace_id": self._trace("approval-decision", approval_id),
        }

    def _approval_response(self, approval: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        return 200, {
            "schema_version": "approval_request.v1",
            "approval": approval,
            "requires_execution_gate": True,
            "trace_id": self._trace("approval", approval["approval_id"]),
        }

    def _rag_chunks(self, collection_id: str) -> list[dict[str, Any]]:
        chunks: list[dict[str, Any]] = []
        for collection in self.rag:
            if collection["collection_id"] != collection_id:
                continue
            for document in collection["documents"]:
                for chunk in document["chunks"]:
                    chunks.append({**document, **chunk})
        return chunks

    def _by_id(self, records: list[dict[str, Any]], key: str, value: str) -> dict[str, Any] | None:
        return next((record for record in records if record.get(key) == value), None)

    def _load_json(self, relative_path: str) -> dict[str, Any]:
        return json.loads((self.root / relative_path).read_text(encoding="utf-8"))

    def _trace(self, prefix: str, value: str) -> str:
        token = re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-") or "request"
        return f"trace-{prefix}-{token}"

    def _error(self, status: int, error_code: str, message: str) -> tuple[int, dict[str, Any]]:
        return status, {
            "error_code": error_code,
            "message": message,
            "trace_id": self._trace("error", error_code),
        }
