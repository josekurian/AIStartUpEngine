"""Deterministic source-to-Fusion field mapping engine.

This module provides the first runnable field mapping foundation. It is not an
AI caller; it records the local-first route used for mapping governance and
returns deterministic mapping recommendations that can be reviewed, exported,
or fed into HDL/FBDI builders.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from aifusionmigrationengine.model_routing import select_model_route


@dataclass(frozen=True)
class SourceField:
    name: str
    data_type: str = "STRING"
    nullable: bool = True
    description: str = ""


@dataclass(frozen=True)
class MappingRule:
    source_field: str
    target_field: str
    target_object: str
    migration_method: str
    transformation: str = "direct"
    confidence: float = 1.0
    requires_review: bool = False
    notes: str = ""


@dataclass
class FieldMappingRequest:
    project_name: str
    source: str
    module: str
    source_fields: list[SourceField]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class FieldMappingReport:
    mapping_id: str
    project_name: str
    source: str
    module: str
    generated_at: str
    mapped_fields: list[dict[str, Any]]
    unmapped_fields: list[dict[str, Any]]
    review_required: list[dict[str, Any]]
    coverage: dict[str, Any]
    model_route: dict[str, Any]
    audit_event: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


PROFILE_RULES: dict[tuple[str, str], list[MappingRule]] = {
    ("EBS", "GL"): [
        MappingRule("LEDGER_NAME", "LEDGER_NAME", "JournalImportTemplate", "FBDI"),
        MappingRule("ACCOUNTING_DATE", "ACCOUNTING_DATE", "JournalImportTemplate", "FBDI"),
        MappingRule("CURRENCY_CODE", "CURRENCY_CODE", "JournalImportTemplate", "FBDI"),
        MappingRule("JE_CATEGORY", "USER_JE_CATEGORY_NAME", "JournalImportTemplate", "FBDI"),
        MappingRule("JE_SOURCE", "USER_JE_SOURCE_NAME", "JournalImportTemplate", "FBDI"),
        MappingRule("SEGMENT1", "SEGMENT1", "JournalImportTemplate", "FBDI"),
        MappingRule("SEGMENT2", "SEGMENT2", "JournalImportTemplate", "FBDI"),
        MappingRule("SEGMENT3", "SEGMENT3", "JournalImportTemplate", "FBDI"),
        MappingRule("ENTERED_DR", "ENTERED_DR", "JournalImportTemplate", "FBDI"),
        MappingRule("ENTERED_CR", "ENTERED_CR", "JournalImportTemplate", "FBDI"),
        MappingRule("DESCRIPTION", "DESCRIPTION", "JournalImportTemplate", "FBDI"),
    ],
    ("EBS", "AP"): [
        MappingRule("ORG_ID", "OPERATING_UNIT", "ApInvoicesInterface", "FBDI", "lookup", 0.85, True, "Operating unit lookup must be validated."),
        MappingRule("VENDOR_NUM", "SUPPLIER_NUMBER", "ApInvoicesInterface", "FBDI"),
        MappingRule("VENDOR_SITE_CODE", "SUPPLIER_SITE_CODE", "ApInvoicesInterface", "FBDI"),
        MappingRule("INVOICE_NUM", "INVOICE_NUMBER", "ApInvoicesInterface", "FBDI"),
        MappingRule("INVOICE_DATE", "INVOICE_DATE", "ApInvoicesInterface", "FBDI"),
        MappingRule("INVOICE_AMOUNT", "INVOICE_AMOUNT", "ApInvoicesInterface", "FBDI"),
        MappingRule("INVOICE_CURRENCY_CODE", "CURRENCY_CODE", "ApInvoicesInterface", "FBDI"),
        MappingRule("TERMS_NAME", "PAYMENT_TERMS_NAME", "ApInvoicesInterface", "FBDI", "lookup", 0.9, True, "Payment term names must match Fusion setup."),
        MappingRule("LINE_NUMBER", "LINE_NUMBER", "ApInvoicesInterface", "FBDI"),
        MappingRule("LINE_TYPE_LOOKUP_CODE", "LINE_TYPE_LOOKUP_CODE", "ApInvoicesInterface", "FBDI"),
        MappingRule("DIST_CODE_COMBINATION_ID", "DIST_CODE_COMBINATION_ID", "ApInvoicesInterface", "FBDI", "cross_reference", 0.8, True, "Validate chart of accounts cross-reference."),
    ],
    ("EBS", "HRMS"): [
        MappingRule("EMPLOYEE_NUMBER", "PersonNumber", "Worker", "HDL"),
        MappingRule("HIRE_DATE", "StartDate", "Worker", "HDL"),
        MappingRule("DATE_OF_BIRTH", "DateOfBirth", "Worker", "HDL"),
        MappingRule("EMPLOYMENT_CATEGORY", "CategoryCode", "Worker", "HDL", "lookup", 0.85, True, "Validate category code values."),
        MappingRule("ASSIGNMENT_NUMBER", "AssignmentNumber", "Assignment", "HDL"),
        MappingRule("BUSINESS_GROUP", "BusinessUnitShortCode", "Assignment", "HDL", "lookup", 0.8, True, "Map EBS business group to Fusion business unit."),
        MappingRule("ORGANIZATION_NAME", "DepartmentName", "Assignment", "HDL"),
        MappingRule("JOB_CODE", "JobCode", "Assignment", "HDL"),
    ],
    ("PEOPLESOFT", "CORE_HR"): [
        MappingRule("EMPLID", "PersonNumber", "Worker", "HDL"),
        MappingRule("HIRE_DT", "StartDate", "Worker", "HDL"),
        MappingRule("BIRTHDATE", "DateOfBirth", "Worker", "HDL"),
        MappingRule("EMPL_CLASS", "CategoryCode", "Worker", "HDL", "lookup", 0.85, True, "Validate employee class to worker category mapping."),
        MappingRule("EMPL_RCD", "AssignmentNumber", "Assignment", "HDL", "derive", 0.75, True, "Assignment number should be derived from EMPLID and employee record."),
        MappingRule("BUSINESS_UNIT", "BusinessUnitShortCode", "Assignment", "HDL"),
        MappingRule("DEPTID", "DepartmentName", "Assignment", "HDL", "lookup", 0.8, True, "Department IDs require Fusion department lookup."),
        MappingRule("JOBCODE", "JobCode", "Assignment", "HDL"),
    ],
    ("PEOPLESOFT", "GL"): [
        MappingRule("BUSINESS_UNIT", "LEDGER_NAME", "JournalImportTemplate", "FBDI", "lookup", 0.8, True, "Business unit to ledger mapping must be validated."),
        MappingRule("JOURNAL_DATE", "ACCOUNTING_DATE", "JournalImportTemplate", "FBDI"),
        MappingRule("CURRENCY_CD", "CURRENCY_CODE", "JournalImportTemplate", "FBDI"),
        MappingRule("ACCOUNT", "SEGMENT1", "JournalImportTemplate", "FBDI"),
        MappingRule("DEPTID", "SEGMENT2", "JournalImportTemplate", "FBDI"),
        MappingRule("PRODUCT", "SEGMENT3", "JournalImportTemplate", "FBDI"),
        MappingRule("MONETARY_AMOUNT_DR", "ENTERED_DR", "JournalImportTemplate", "FBDI"),
        MappingRule("MONETARY_AMOUNT_CR", "ENTERED_CR", "JournalImportTemplate", "FBDI"),
        MappingRule("DESCR", "DESCRIPTION", "JournalImportTemplate", "FBDI"),
    ],
    ("PEOPLESOFT", "AP"): [
        MappingRule("BUSINESS_UNIT", "OPERATING_UNIT", "ApInvoicesInterface", "FBDI", "lookup", 0.85, True, "Business unit to operating unit mapping must be validated."),
        MappingRule("VENDOR_ID", "SUPPLIER_NUMBER", "ApInvoicesInterface", "FBDI"),
        MappingRule("VNDR_LOC", "SUPPLIER_SITE_CODE", "ApInvoicesInterface", "FBDI"),
        MappingRule("INVOICE_ID", "INVOICE_NUMBER", "ApInvoicesInterface", "FBDI"),
        MappingRule("INVOICE_DT", "INVOICE_DATE", "ApInvoicesInterface", "FBDI"),
        MappingRule("GROSS_AMT", "INVOICE_AMOUNT", "ApInvoicesInterface", "FBDI"),
        MappingRule("CURRENCY_CD", "CURRENCY_CODE", "ApInvoicesInterface", "FBDI"),
    ],
}


CUSTOM_FIELD_PREFIXES = ("ATTRIBUTE", "DFF", "KFF", "CUSTOM", "XX", "XXX")


class FieldMappingEngine:
    """Creates deterministic mapping recommendations for supported modules."""

    def list_profiles(self) -> list[dict[str, Any]]:
        profiles = []
        for source, module in sorted(PROFILE_RULES):
            rules = PROFILE_RULES[(source, module)]
            profiles.append(
                {
                    "source": source,
                    "module": module,
                    "field_count": len(rules),
                    "target_objects": sorted({rule.target_object for rule in rules}),
                    "migration_methods": sorted({rule.migration_method for rule in rules}),
                }
            )
        return profiles

    def build_mapping(self, request: FieldMappingRequest) -> FieldMappingReport:
        source = request.source.upper()
        module = request.module.upper()
        route = select_model_route("mapping", request.metadata).to_dict()
        rules = {
            rule.source_field.upper(): rule
            for rule in PROFILE_RULES.get((source, module), [])
        }

        mapped_fields: list[dict[str, Any]] = []
        unmapped_fields: list[dict[str, Any]] = []
        review_required: list[dict[str, Any]] = []

        for source_field in request.source_fields:
            normalized_name = source_field.name.upper()
            rule = rules.get(normalized_name)
            if rule:
                mapped = {
                    "source_field": asdict(source_field),
                    "target_field": rule.target_field,
                    "target_object": rule.target_object,
                    "migration_method": rule.migration_method,
                    "transformation": rule.transformation,
                    "confidence": rule.confidence,
                    "requires_review": rule.requires_review,
                    "notes": rule.notes,
                }
                mapped_fields.append(mapped)
                if rule.requires_review:
                    review_required.append(mapped)
                continue

            suggested = self._classify_unmapped(source_field)
            unmapped_fields.append(suggested)
            if suggested["requires_review"]:
                review_required.append(suggested)

        total = len(request.source_fields)
        mapped_count = len(mapped_fields)
        coverage = {
            "source_field_count": total,
            "mapped_field_count": mapped_count,
            "unmapped_field_count": len(unmapped_fields),
            "review_required_count": len(review_required),
            "coverage_percent": round((mapped_count / total) * 100, 1) if total else 0.0,
            "profile_found": bool(rules),
        }

        generated_at = datetime.now(UTC).isoformat()
        audit_event = {
            "event_type": "migration.field_mapping.generated",
            "timestamp": generated_at,
            "project_name": request.project_name,
            "source": source,
            "module": module,
            "tool_intent": "source_to_fusion_field_mapping",
            "policy_decision": "dry_run_mapping_recommendation",
            "approval_state": "review_required" if review_required else "not_required",
            "model_route": route,
            "metrics": coverage,
        }

        return FieldMappingReport(
            mapping_id=f"map_{uuid4().hex}",
            project_name=request.project_name,
            source=source,
            module=module,
            generated_at=generated_at,
            mapped_fields=mapped_fields,
            unmapped_fields=unmapped_fields,
            review_required=review_required,
            coverage=coverage,
            model_route=route,
            audit_event=audit_event,
        )

    def _classify_unmapped(self, source_field: SourceField) -> dict[str, Any]:
        normalized_name = source_field.name.upper()
        is_custom = normalized_name.startswith(CUSTOM_FIELD_PREFIXES)
        if is_custom:
            return {
                "source_field": asdict(source_field),
                "classification": "custom_or_flexfield_candidate",
                "suggested_target": "Fusion extensible flexfield or descriptive flexfield",
                "confidence": 0.45,
                "requires_review": True,
                "notes": "Custom fields require functional owner review before mapping.",
            }
        return {
            "source_field": asdict(source_field),
            "classification": "unmapped_standard_field",
            "suggested_target": None,
            "confidence": 0.0,
            "requires_review": True,
            "notes": "No prebuilt mapping profile rule exists for this field.",
        }
