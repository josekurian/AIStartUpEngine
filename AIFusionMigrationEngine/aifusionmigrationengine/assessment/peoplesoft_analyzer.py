"""PeopleSoft source system analyzer.

Discovers PS modules, record volumes, customizations, and integration points.
Maps to Oracle Fusion targets and scores migration readiness.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PSVersion(str, Enum):
    V89  = "8.9"
    V91  = "9.1"
    V92  = "9.2"


class PSModule(str, Enum):
    # HCM
    CORE_HR      = "CORE_HR"
    PAYROLL      = "PAYROLL"
    BENEFITS     = "BENEFITS"
    TIME_LABOR   = "TIME_LABOR"
    TALENT       = "TALENT"
    RECRUITING   = "RECRUITING"
    LEARNING     = "LEARNING"
    ABSENCE      = "ABSENCE"
    # Financials
    GL           = "GL"
    AP           = "AP"
    AR           = "AR"
    ASSETS       = "ASSETS"
    PROCUREMENT  = "PROCUREMENT"
    # Campus
    CAMPUS_SOL   = "CAMPUS_SOL"


FUSION_TARGET_MAP: dict[PSModule, dict[str, str]] = {
    PSModule.CORE_HR:     {"fusion_module": "HCM", "fusion_app": "Core HR",            "migration_method": "HDL"},
    PSModule.PAYROLL:     {"fusion_module": "HCM", "fusion_app": "Payroll",             "migration_method": "HDL+HSDL"},
    PSModule.BENEFITS:    {"fusion_module": "HCM", "fusion_app": "Benefits",            "migration_method": "HDL"},
    PSModule.TIME_LABOR:  {"fusion_module": "HCM", "fusion_app": "Time and Labor",      "migration_method": "HDL"},
    PSModule.TALENT:      {"fusion_module": "HCM", "fusion_app": "Talent Management",   "migration_method": "REST+HDL"},
    PSModule.RECRUITING:  {"fusion_module": "HCM", "fusion_app": "Recruiting Cloud",    "migration_method": "REST"},
    PSModule.LEARNING:    {"fusion_module": "HCM", "fusion_app": "Learning Cloud",      "migration_method": "REST"},
    PSModule.ABSENCE:     {"fusion_module": "HCM", "fusion_app": "Absence Management",  "migration_method": "HDL"},
    PSModule.GL:          {"fusion_module": "ERP", "fusion_app": "General Ledger",      "migration_method": "FBDI"},
    PSModule.AP:          {"fusion_module": "ERP", "fusion_app": "Payables",            "migration_method": "FBDI"},
    PSModule.AR:          {"fusion_module": "ERP", "fusion_app": "Receivables",         "migration_method": "FBDI"},
    PSModule.ASSETS:      {"fusion_module": "ERP", "fusion_app": "Fixed Assets",        "migration_method": "FBDI"},
    PSModule.PROCUREMENT: {"fusion_module": "SCM", "fusion_app": "Procurement",         "migration_method": "FBDI+REST"},
    PSModule.CAMPUS_SOL:  {"fusion_module": "CX",  "fusion_app": "Not Direct Mapped",   "migration_method": "CUSTOM"},
}


@dataclass
class PSCustomization:
    app_engine_count: int = 0        # App Engine programs
    component_interface_count: int = 0
    peoplecode_custom_count: int = 0  # Custom PeopleCode
    integration_broker_count: int = 0 # IB service operations
    query_custom_count: int = 0       # PS Query customizations

    @property
    def total(self) -> int:
        return (self.app_engine_count + self.component_interface_count
                + self.peoplecode_custom_count + self.integration_broker_count
                + self.query_custom_count)


@dataclass
class PSModuleAssessment:
    module: PSModule
    enabled: bool
    record_count: int = 0
    data_volume_gb: float = 0.0
    customizations: PSCustomization = field(default_factory=PSCustomization)
    integration_count: int = 0
    fusion_target: dict[str, str] = field(default_factory=dict)
    complexity_score: float = 0.0
    readiness_score: float = 0.0
    recommended_wave: int = 1
    notes: list[str] = field(default_factory=list)

    def compute_scores(self) -> None:
        cust_norm  = min(self.customizations.total / 200, 1.0)
        vol_norm   = min(self.data_volume_gb / 500, 1.0)
        iface_norm = min(self.integration_count / 50, 1.0)

        self.complexity_score = round(
            (cust_norm * 0.45 + vol_norm * 0.20 + iface_norm * 0.35) * 100, 1
        )
        base = 100 - self.complexity_score
        if self.module == PSModule.CAMPUS_SOL:
            base = max(base - 20, 0)
            self.notes.append("Campus Solutions has no direct Fusion equivalent — custom strategy required.")
        self.readiness_score = round(base, 1)
        self.recommended_wave = 1 if self.readiness_score >= 70 else (2 if self.readiness_score >= 45 else 3)


@dataclass
class PSAssessmentResult:
    version: PSVersion
    total_modules_enabled: int = 0
    assessments: list[PSModuleAssessment] = field(default_factory=list)
    overall_complexity: float = 0.0
    overall_readiness: float = 0.0
    estimated_months: int = 0
    recommended_waves: int = 0
    executive_summary: str = ""

    def build_summary(self) -> None:
        enabled = [a for a in self.assessments if a.enabled]
        if not enabled:
            return
        self.total_modules_enabled = len(enabled)
        self.overall_complexity = round(sum(a.complexity_score for a in enabled) / len(enabled), 1)
        self.overall_readiness  = round(sum(a.readiness_score for a in enabled) / len(enabled), 1)
        self.recommended_waves  = max(a.recommended_wave for a in enabled)
        self.estimated_months   = self.recommended_waves * 3 + 2
        self.executive_summary = (
            f"PeopleSoft {self.version.value} assessment complete. "
            f"{self.total_modules_enabled} modules in scope. "
            f"Overall readiness: {self.overall_readiness}/100. "
            f"Recommended {self.recommended_waves}-wave migration "
            f"estimated at {self.estimated_months} months."
        )


class PeopleSoftAnalyzer:
    def __init__(self, version: PSVersion = PSVersion.V92):
        self.version = version

    def analyze_module(self, module: PSModule, **kwargs: Any) -> PSModuleAssessment:
        customizations = PSCustomization(**kwargs.pop("customizations", {}))
        assessment = PSModuleAssessment(
            module=module, enabled=True,
            customizations=customizations,
            fusion_target=FUSION_TARGET_MAP.get(module, {}),
            **kwargs,
        )
        assessment.compute_scores()
        return assessment

    def run_full_assessment(self, modules: list[dict[str, Any]]) -> PSAssessmentResult:
        result = PSAssessmentResult(version=self.version)
        for m_data in modules:
            module_enum = PSModule(m_data.pop("module"))
            assessment  = self.analyze_module(module_enum, **m_data)
            result.assessments.append(assessment)
        result.build_summary()
        return result
