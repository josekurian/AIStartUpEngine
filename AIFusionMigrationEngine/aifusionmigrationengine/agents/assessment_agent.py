"""Migration Assessment Agent.

AI agent that orchestrates source system assessment, produces a scored
module inventory, wave plan, and executive summary. Consumes AIMemoryEngine
to persist assessment state and AIRulesEngineO for validation rules.
"""
from __future__ import annotations
import json
import os
import re
from dataclasses import asdict, dataclass
from datetime import datetime, UTC
from typing import Any

from aifusionmigrationengine.assessment.ebs_analyzer import (
    EBSAnalyzer, EBSVersion, EBSModule, RICEInventory, EBSAssessmentResult,
)
from aifusionmigrationengine.assessment.peoplesoft_analyzer import (
    PeopleSoftAnalyzer, PSVersion, PSModule, PSCustomization, PSAssessmentResult,
)
from aifusionmigrationengine.model_routing import select_model_route

SAFE_ARTIFACT_NAME_PATTERN = re.compile(r"[^A-Za-z0-9_.-]+")


@dataclass
class AssessmentRequest:
    source: str               # "EBS" | "PEOPLESOFT"
    project_name: str
    customer_name: str
    source_version: str       # "R12.2" | "9.2" etc.
    modules: list[dict[str, Any]]
    metadata: dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class AssessmentReport:
    project_name: str
    customer_name: str
    source: str
    source_version: str
    assessment_date: str
    summary: str
    total_modules: int
    overall_complexity: float
    overall_readiness: float
    estimated_months: int
    recommended_waves: int
    module_details: list[dict[str, Any]]
    wave_plan: dict[str, list[str]]
    next_steps: list[str]
    model_route: dict[str, Any]
    audit_event: dict[str, Any]

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)


class AssessmentAgent:
    """
    Migration Assessment Agent.

    Orchestrates EBS or PeopleSoft source system analysis, scores each module,
    generates a wave plan, and writes results to AIMemoryEngine.

    Shared services:
      - AIMemoryEngine: persists project assessment state
      - AIRulesEngineO: validates migration rules and compliance
      - AIAgentFactory: this agent is created/governed by AIAgentFactory
    """

    AGENT_ID = "migration.assessment.v1"

    def __init__(
        self,
        memory_engine_url: str | None = None,
        rules_engine_url: str | None = None,
        artifacts_dir: str | None = None,
    ) -> None:
        self.memory_url = memory_engine_url or os.getenv(
            "AIMEMORYENGINE_URL", "http://localhost:8071"
        )
        self.rules_url = rules_engine_url or os.getenv(
            "AIRULESENGINEO_URL", "http://localhost:8050"
        )
        self.artifacts_dir = artifacts_dir

    def run(self, request: AssessmentRequest) -> AssessmentReport:
        """Execute the full assessment workflow."""
        print(f"[AssessmentAgent] Starting assessment: {request.project_name}")
        print(f"  Source: {request.source} {request.source_version}")
        print(f"  Modules: {len(request.modules)}")
        model_route = select_model_route("assessment", request.metadata)

        if request.source.upper() == "EBS":
            result = self._run_ebs_assessment(request)
        elif request.source.upper() in ("PEOPLESOFT", "PS"):
            result = self._run_ps_assessment(request)
        else:
            raise ValueError(f"Unknown source system: {request.source}")

        report = self._build_report(request, result, model_route.to_dict())
        self._persist_to_memory(request.project_name, report)
        return report

    def _run_ebs_assessment(self, request: AssessmentRequest) -> EBSAssessmentResult:
        try:
            version = EBSVersion(request.source_version)
        except ValueError:
            version = EBSVersion.R12_2
        analyzer = EBSAnalyzer(version=version)
        return analyzer.run_full_assessment(request.modules)

    def _run_ps_assessment(self, request: AssessmentRequest) -> PSAssessmentResult:
        try:
            version = PSVersion(request.source_version)
        except ValueError:
            version = PSVersion.V92
        analyzer = PeopleSoftAnalyzer(version=version)
        return analyzer.run_full_assessment(request.modules)

    def _build_report(
        self,
        request: AssessmentRequest,
        result: EBSAssessmentResult | PSAssessmentResult,
        model_route: dict[str, Any],
    ) -> AssessmentReport:
        # Build wave plan
        wave_plan: dict[str, list[str]] = {}
        module_details: list[dict[str, Any]] = []

        for assessment in result.assessments:
            wave_key = f"Wave {assessment.recommended_wave}"
            module_name = assessment.module.value
            wave_plan.setdefault(wave_key, []).append(module_name)
            module_details.append({
                "module": module_name,
                "fusion_target": getattr(assessment, "fusion_target", {}),
                "complexity_score": assessment.complexity_score,
                "readiness_score": assessment.readiness_score,
                "recommended_wave": assessment.recommended_wave,
                "record_count": assessment.record_count,
                "notes": assessment.notes,
            })

        next_steps = [
            "Review module readiness scores with business stakeholders.",
            "Finalize RICE inventory and customization disposition decisions.",
            "Procure Oracle Fusion Cloud environment (DEV, TEST, PROD).",
            "Assign migration team leads per Fusion module.",
            "Begin Wave 1 field mapping and data extraction templates.",
            "Schedule kick-off workshop with Oracle CSM and implementation partner.",
        ]

        assessment_date = datetime.now(UTC).strftime("%Y-%m-%d")
        audit_event = self._build_audit_event(request, result, model_route)

        return AssessmentReport(
            project_name=request.project_name,
            customer_name=request.customer_name,
            source=request.source,
            source_version=request.source_version,
            assessment_date=assessment_date,
            summary=result.executive_summary,
            total_modules=result.total_modules_enabled,
            overall_complexity=result.overall_complexity,
            overall_readiness=result.overall_readiness,
            estimated_months=result.estimated_months,
            recommended_waves=result.recommended_waves,
            module_details=module_details,
            wave_plan=wave_plan,
            next_steps=next_steps,
            model_route=model_route,
            audit_event=audit_event,
        )

    def _build_audit_event(
        self,
        request: AssessmentRequest,
        result: EBSAssessmentResult | PSAssessmentResult,
        model_route: dict[str, Any],
    ) -> dict[str, Any]:
        source_modules = [
            str(module.get("module", "")).upper()
            for module in request.modules
            if module.get("module")
        ]
        return {
            "event_type": "migration.assessment.completed",
            "agent_id": self.AGENT_ID,
            "timestamp": datetime.now(UTC).isoformat(),
            "project_name": request.project_name,
            "customer_name": request.customer_name,
            "source": request.source.upper(),
            "source_version": request.source_version,
            "source_module_ids": source_modules,
            "tool_intent": "source_system_readiness_assessment",
            "policy_decision": "dry_run_report_only",
            "approval_state": "not_required",
            "model_route": model_route,
            "metrics": {
                "total_modules": result.total_modules_enabled,
                "overall_complexity": result.overall_complexity,
                "overall_readiness": result.overall_readiness,
                "recommended_waves": result.recommended_waves,
            },
        }

    def _persist_to_memory(self, project_name: str, report: AssessmentReport) -> None:
        """Write assessment to AIMemoryEngine (stub — real call uses httpx)."""
        artifacts_dir = self.artifacts_dir or os.path.join(
            os.path.dirname(__file__), "..", "..", "artifacts", "assessments",
        )
        os.makedirs(artifacts_dir, exist_ok=True)
        safe_name = self._safe_artifact_name(project_name)
        path = os.path.join(artifacts_dir, f"{safe_name}_assessment.json")
        with open(path, "w") as f:
            f.write(report.to_json())
        print(f"[AssessmentAgent] Assessment saved → {path}")

    def _safe_artifact_name(self, value: str) -> str:
        normalized = SAFE_ARTIFACT_NAME_PATTERN.sub("_", value.strip().lower())
        normalized = normalized.strip("._-")
        return normalized or "migration_project"
