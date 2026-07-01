"""EBS source system analyzer.

Discovers EBS modules, RICE object inventory, data volumes, and customizations.
Produces a readiness score and wave plan recommendation for each module.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EBSVersion(str, Enum):
    V11I   = "11i"
    R12_1  = "R12.1"
    R12_2  = "R12.2"


class EBSModule(str, Enum):
    GL   = "GL"   # General Ledger
    AP   = "AP"   # Payables
    AR   = "AR"   # Receivables
    FA   = "FA"   # Fixed Assets
    CM   = "CM"   # Cash Management
    PO   = "PO"   # Purchasing
    INV  = "INV"  # Inventory
    OM   = "OM"   # Order Management
    WIP  = "WIP"  # Work In Process
    BOM  = "BOM"  # Bills of Material
    MFG  = "MFG"  # Manufacturing
    PA   = "PA"   # Projects / Costing
    HRMS = "HRMS" # Human Resources
    PAY  = "PAY"  # Payroll
    BEN  = "BEN"  # Benefits
    OTL  = "OTL"  # Time & Labor
    OAB  = "OAB"  # Advanced Benefits
    IEX  = "IEX"  # Collections
    CRM  = "CRM"  # Customer Relationship
    AOL  = "AOL"  # Application Object Library (security/workflows)


FUSION_TARGET_MAP: dict[EBSModule, dict[str, str]] = {
    EBSModule.GL:   {"fusion_module": "ERP", "fusion_app": "General Ledger",       "migration_method": "FBDI"},
    EBSModule.AP:   {"fusion_module": "ERP", "fusion_app": "Payables",              "migration_method": "FBDI"},
    EBSModule.AR:   {"fusion_module": "ERP", "fusion_app": "Receivables",           "migration_method": "FBDI"},
    EBSModule.FA:   {"fusion_module": "ERP", "fusion_app": "Fixed Assets",          "migration_method": "FBDI"},
    EBSModule.CM:   {"fusion_module": "ERP", "fusion_app": "Cash Management",       "migration_method": "REST"},
    EBSModule.PO:   {"fusion_module": "SCM", "fusion_app": "Procurement",           "migration_method": "FBDI+REST"},
    EBSModule.INV:  {"fusion_module": "SCM", "fusion_app": "Inventory Management",  "migration_method": "REST+FBDI"},
    EBSModule.OM:   {"fusion_module": "SCM", "fusion_app": "Order Management",      "migration_method": "REST"},
    EBSModule.WIP:  {"fusion_module": "SCM", "fusion_app": "Manufacturing",         "migration_method": "REST"},
    EBSModule.BOM:  {"fusion_module": "SCM", "fusion_app": "Product Hub",           "migration_method": "REST"},
    EBSModule.MFG:  {"fusion_module": "SCM", "fusion_app": "Manufacturing",         "migration_method": "REST"},
    EBSModule.PA:   {"fusion_module": "ERP", "fusion_app": "Project Management",    "migration_method": "REST+FBDI"},
    EBSModule.HRMS: {"fusion_module": "HCM", "fusion_app": "Core HR",               "migration_method": "HDL"},
    EBSModule.PAY:  {"fusion_module": "HCM", "fusion_app": "Payroll",               "migration_method": "HDL+HSDL"},
    EBSModule.BEN:  {"fusion_module": "HCM", "fusion_app": "Benefits",              "migration_method": "HDL"},
    EBSModule.OTL:  {"fusion_module": "HCM", "fusion_app": "Time and Labor",        "migration_method": "HDL"},
    EBSModule.OAB:  {"fusion_module": "HCM", "fusion_app": "Advanced Benefits",     "migration_method": "HDL"},
    EBSModule.AOL:  {"fusion_module": "ERP", "fusion_app": "Security Console",      "migration_method": "REST"},
}

COMPLEXITY_WEIGHTS = {
    "customization_count": 0.30,
    "rice_object_count":   0.25,
    "data_volume_gb":      0.15,
    "interface_count":     0.20,
    "workflow_count":      0.10,
}


@dataclass
class RICEInventory:
    """RICE object inventory for a module."""
    reports:     int = 0  # Custom reports (BI Publisher, Discoverer)
    interfaces:  int = 0  # Inbound/outbound interfaces
    conversions: int = 0  # Data conversion programs
    extensions:  int = 0  # Custom forms, OAF, workflow extensions
    enhancements: int = 0 # Application enhancements (RICE-E)

    @property
    def total(self) -> int:
        return self.reports + self.interfaces + self.conversions + self.extensions + self.enhancements


@dataclass
class EBSModuleAssessment:
    """Assessment result for a single EBS module."""
    module: EBSModule
    enabled: bool
    record_count: int = 0
    data_volume_gb: float = 0.0
    customization_count: int = 0
    rice: RICEInventory = field(default_factory=RICEInventory)
    workflow_count: int = 0
    fusion_target: dict[str, str] = field(default_factory=dict)
    complexity_score: float = 0.0   # 0-100, higher = more complex
    readiness_score: float = 0.0    # 0-100, higher = more ready
    recommended_wave: int = 1
    notes: list[str] = field(default_factory=list)

    def compute_scores(self) -> None:
        """Compute complexity and readiness scores."""
        # Normalize individual dimensions
        cust_norm  = min(self.customization_count / 200, 1.0)
        rice_norm  = min(self.rice.total / 100, 1.0)
        vol_norm   = min(self.data_volume_gb / 500, 1.0)
        iface_norm = min(self.rice.interfaces / 50, 1.0)
        wf_norm    = min(self.workflow_count / 100, 1.0)

        self.complexity_score = round(
            (cust_norm  * COMPLEXITY_WEIGHTS["customization_count"]
           + rice_norm  * COMPLEXITY_WEIGHTS["rice_object_count"]
           + vol_norm   * COMPLEXITY_WEIGHTS["data_volume_gb"]
           + iface_norm * COMPLEXITY_WEIGHTS["interface_count"]
           + wf_norm    * COMPLEXITY_WEIGHTS["workflow_count"]) * 100, 1
        )

        # Readiness = inverse complexity + bonus for standard modules
        base = 100 - self.complexity_score
        if self.customization_count == 0:
            base = min(base + 10, 100)
        self.readiness_score = round(base, 1)

        # Wave assignment
        if self.readiness_score >= 75:
            self.recommended_wave = 1
        elif self.readiness_score >= 50:
            self.recommended_wave = 2
        else:
            self.recommended_wave = 3


@dataclass
class EBSAssessmentResult:
    """Full EBS assessment output."""
    version: EBSVersion
    total_modules_enabled: int = 0
    assessments: list[EBSModuleAssessment] = field(default_factory=list)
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
        self.overall_complexity = round(
            sum(a.complexity_score for a in enabled) / len(enabled), 1)
        self.overall_readiness  = round(
            sum(a.readiness_score for a in enabled) / len(enabled), 1)
        self.recommended_waves  = max(a.recommended_wave for a in enabled)
        # Rough time estimate: 3 months per wave plus 1 month assessment/cutover
        self.estimated_months   = self.recommended_waves * 3 + 2
        self.executive_summary = (
            f"EBS {self.version.value} assessment complete. "
            f"{self.total_modules_enabled} modules in scope. "
            f"Overall complexity: {self.overall_complexity}/100. "
            f"Overall readiness: {self.overall_readiness}/100. "
            f"Recommended {self.recommended_waves}-wave migration "
            f"estimated at {self.estimated_months} months."
        )


class EBSAnalyzer:
    """Analyzes an EBS instance and produces migration assessment."""

    def __init__(self, version: EBSVersion = EBSVersion.R12_2):
        self.version = version

    def analyze_module(
        self,
        module: EBSModule,
        *,
        record_count: int = 0,
        data_volume_gb: float = 0.0,
        customization_count: int = 0,
        rice: RICEInventory | None = None,
        workflow_count: int = 0,
    ) -> EBSModuleAssessment:
        """Assess a single EBS module."""
        assessment = EBSModuleAssessment(
            module=module,
            enabled=True,
            record_count=record_count,
            data_volume_gb=data_volume_gb,
            customization_count=customization_count,
            rice=rice or RICEInventory(),
            workflow_count=workflow_count,
            fusion_target=FUSION_TARGET_MAP.get(module, {}),
        )
        assessment.compute_scores()

        if customization_count > 100:
            assessment.notes.append(
                f"High customization count ({customization_count}) — "
                "evaluate which customizations are standard in Fusion before conversion."
            )
        if rice and rice.interfaces > 20:
            assessment.notes.append(
                f"{rice.interfaces} interfaces detected — "
                "map to OIC adapters or Fusion REST APIs."
            )
        return assessment

    def run_full_assessment(
        self, modules: list[dict[str, Any]]
    ) -> EBSAssessmentResult:
        """Run assessment across all provided modules."""
        result = EBSAssessmentResult(version=self.version)
        for m_data in modules:
            module_enum = EBSModule(m_data["module"])
            rice = RICEInventory(**m_data.get("rice", {}))
            assessment = self.analyze_module(
                module=module_enum,
                record_count=m_data.get("record_count", 0),
                data_volume_gb=m_data.get("data_volume_gb", 0.0),
                customization_count=m_data.get("customization_count", 0),
                rice=rice,
                workflow_count=m_data.get("workflow_count", 0),
            )
            result.assessments.append(assessment)
        result.build_summary()
        return result
