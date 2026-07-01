"""Tests for EBS and PeopleSoft assessment engines."""
import pytest
from aifusionmigrationengine.assessment.ebs_analyzer import (
    EBSAnalyzer, EBSVersion, EBSModule, RICEInventory,
)
from aifusionmigrationengine.assessment.peoplesoft_analyzer import (
    PeopleSoftAnalyzer, PSVersion, PSModule, PSCustomization,
)


class TestEBSAnalyzer:

    def test_simple_module_scores_low_complexity(self):
        analyzer = EBSAnalyzer(EBSVersion.R12_2)
        result = analyzer.analyze_module(
            EBSModule.GL,
            record_count=1000,
            customization_count=0,
            rice=RICEInventory(),
        )
        assert result.complexity_score < 20
        assert result.readiness_score > 80

    def test_high_customization_increases_complexity(self):
        analyzer = EBSAnalyzer(EBSVersion.R12_2)
        low = analyzer.analyze_module(EBSModule.HRMS, customization_count=0)
        high = analyzer.analyze_module(EBSModule.HRMS, customization_count=200)
        assert high.complexity_score > low.complexity_score
        assert high.readiness_score < low.readiness_score

    def test_wave_assignment(self):
        analyzer = EBSAnalyzer(EBSVersion.R12_2)
        easy = analyzer.analyze_module(EBSModule.GL, customization_count=0)
        hard = analyzer.analyze_module(
            EBSModule.HRMS,
            customization_count=200,
            rice=RICEInventory(interfaces=50, extensions=80),
            workflow_count=100,
        )
        assert easy.recommended_wave <= 2
        assert hard.recommended_wave >= 2

    def test_full_assessment_builds_summary(self):
        analyzer = EBSAnalyzer(EBSVersion.R12_2)
        result = analyzer.run_full_assessment([
            {"module": "GL",   "record_count": 500000, "customization_count": 10, "rice": {"interfaces": 5}},
            {"module": "HRMS", "record_count": 25000,  "customization_count": 80, "rice": {"extensions": 40}},
            {"module": "AP",   "record_count": 100000, "customization_count": 5},
        ])
        assert result.total_modules_enabled == 3
        assert 0 <= result.overall_complexity <= 100
        assert 0 <= result.overall_readiness  <= 100
        assert result.estimated_months > 0
        assert result.executive_summary

    def test_fusion_target_map_populated(self):
        analyzer = EBSAnalyzer()
        result = analyzer.analyze_module(EBSModule.HRMS)
        assert result.fusion_target.get("fusion_module") == "HCM"
        assert result.fusion_target.get("migration_method") == "HDL"


class TestPeopleSoftAnalyzer:

    def test_simple_module_scores_high_readiness(self):
        analyzer = PeopleSoftAnalyzer(PSVersion.V92)
        result = analyzer.analyze_module(PSModule.CORE_HR, record_count=5000)
        assert result.readiness_score > 70

    def test_campus_solutions_penalty(self):
        analyzer = PeopleSoftAnalyzer()
        campus = analyzer.analyze_module(PSModule.CAMPUS_SOL)
        standard = analyzer.analyze_module(PSModule.CORE_HR)
        assert campus.readiness_score < standard.readiness_score
        assert any("Campus" in n for n in campus.notes)

    def test_full_ps_assessment(self):
        analyzer = PeopleSoftAnalyzer(PSVersion.V92)
        result = analyzer.run_full_assessment([
            {"module": "CORE_HR",  "record_count": 15000, "customizations": {"peoplecode_custom_count": 50}},
            {"module": "PAYROLL",  "record_count": 12000, "customizations": {"app_engine_count": 20}},
            {"module": "GL",       "record_count": 200000},
        ])
        assert result.total_modules_enabled == 3
        assert result.executive_summary
        assert result.recommended_waves >= 1
