"""Tests for field mapping engine and API preview."""

import pytest
from fastapi import HTTPException

import aifusionmigrationengine.api as api_module
from aifusionmigrationengine.api import (
    FieldMappingRequestBody,
    SourceFieldInput,
    create_field_mapping,
    create_mapping_artifact_package,
    get_field_mapping,
    list_field_mappings,
    preview_field_mapping,
    validate_migration_package,
    ArtifactPackageRequestBody,
)
from aifusionmigrationengine.mapping.field_mapper import (
    FieldMappingEngine,
    FieldMappingRequest,
    SourceField,
)
from aifusionmigrationengine.mapping.repository import FieldMappingRepository
from aifusionmigrationengine.migration.artifact_package import (
    MigrationArtifactPackageBuilder,
)
from aifusionmigrationengine.migration.package_validator import (
    MigrationPackageValidator,
)


def test_lists_supported_mapping_profiles() -> None:
    profiles = FieldMappingEngine().list_profiles()

    profile_keys = {(profile["source"], profile["module"]) for profile in profiles}
    assert ("EBS", "GL") in profile_keys
    assert ("EBS", "AP") in profile_keys
    assert ("PEOPLESOFT", "CORE_HR") in profile_keys


def test_ebs_ap_mapping_flags_lookup_and_custom_fields_for_review() -> None:
    report = FieldMappingEngine().build_mapping(
        FieldMappingRequest(
            project_name="AP Mapping",
            source="EBS",
            module="AP",
            source_fields=[
                SourceField("VENDOR_NUM"),
                SourceField("INVOICE_NUM"),
                SourceField("TERMS_NAME"),
                SourceField("XX_APPROVER_CODE"),
            ],
        )
    )

    assert report.coverage["mapped_field_count"] == 3
    assert report.coverage["unmapped_field_count"] == 1
    assert report.coverage["coverage_percent"] == 75.0
    assert report.model_route["provider"] == "ollama"
    assert report.model_route["model"] == "phi4:14b"
    assert any(item["target_field"] == "PAYMENT_TERMS_NAME" for item in report.review_required)
    assert any(
        item.get("classification") == "custom_or_flexfield_candidate"
        for item in report.review_required
    )
    assert report.audit_event["event_type"] == "migration.field_mapping.generated"


def test_peoplesoft_core_hr_mapping_uses_hdl_targets() -> None:
    report = FieldMappingEngine().build_mapping(
        FieldMappingRequest(
            project_name="Core HR Mapping",
            source="PEOPLESOFT",
            module="CORE_HR",
            source_fields=[SourceField("EMPLID"), SourceField("HIRE_DT"), SourceField("DEPTID")],
        )
    )

    target_fields = {item["target_field"] for item in report.mapped_fields}
    assert {"PersonNumber", "StartDate", "DepartmentName"} <= target_fields
    assert {item["migration_method"] for item in report.mapped_fields} == {"HDL"}
    assert report.coverage["profile_found"] is True


def test_mapping_api_rejects_unapproved_hosted_route() -> None:
    body = FieldMappingRequestBody(
        project_name="Hosted Mapping",
        source="EBS",
        module="GL",
        source_fields=[SourceFieldInput(name="LEDGER_NAME")],
        metadata={"model_route": {"provider": "hosted", "model": "gpt-5"}},
    )

    with pytest.raises(HTTPException) as exc_info:
        preview_field_mapping(body)

    assert exc_info.value.status_code == 400
    assert "hosted_approval_id" in str(exc_info.value.detail)


def test_mapping_repository_saves_lists_and_loads_report(tmp_path) -> None:
    repository = FieldMappingRepository(tmp_path)
    report = FieldMappingEngine().build_mapping(
        FieldMappingRequest(
            project_name="Saved AP Mapping",
            source="EBS",
            module="AP",
            source_fields=[SourceField("VENDOR_NUM"), SourceField("XX_APPROVER_CODE")],
        )
    )

    saved = repository.save(report)
    listed = repository.list_reports()
    loaded = repository.get(report.mapping_id)

    assert saved["mapping_id"] == report.mapping_id
    assert saved["artifact_path"].endswith(f"{report.mapping_id}.json")
    assert listed == [
        {
            "mapping_id": report.mapping_id,
            "project_name": "Saved AP Mapping",
            "source": "EBS",
            "module": "AP",
            "generated_at": report.generated_at,
            "mapped_field_count": 1,
            "unmapped_field_count": 1,
            "review_required_count": 1,
            "coverage_percent": 50.0,
        }
    ]
    assert loaded is not None
    assert loaded["mapping_id"] == report.mapping_id


def test_mapping_api_create_list_and_get_use_repository(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(api_module, "_mapping_repository", FieldMappingRepository(tmp_path))
    body = FieldMappingRequestBody(
        project_name="API Saved GL Mapping",
        source="EBS",
        module="GL",
        source_fields=[
            SourceFieldInput(name="LEDGER_NAME"),
            SourceFieldInput(name="SEGMENT1"),
        ],
    )

    created = create_field_mapping(body)
    mapping_id = created["report"]["mapping_id"]
    listed = list_field_mappings()
    loaded = get_field_mapping(mapping_id)

    assert created["status"] == "created"
    assert created["report"]["coverage"]["coverage_percent"] == 100.0
    assert listed["count"] == 1
    assert listed["mappings"][0]["mapping_id"] == mapping_id
    assert loaded["report"]["mapping_id"] == mapping_id


def test_mapping_api_get_rejects_invalid_mapping_id() -> None:
    with pytest.raises(HTTPException) as exc_info:
        get_field_mapping("../bad")

    assert exc_info.value.status_code == 400


def test_mapping_api_creates_artifact_package_from_saved_mapping(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(api_module, "_mapping_repository", FieldMappingRepository(tmp_path / "mappings"))
    monkeypatch.setattr(
        api_module,
        "_artifact_package_builder",
        MigrationArtifactPackageBuilder(tmp_path / "packages"),
    )
    body = FieldMappingRequestBody(
        project_name="API AP Package",
        source="EBS",
        module="AP",
        source_fields=[
            SourceFieldInput(name="VENDOR_NUM"),
            SourceFieldInput(name="INVOICE_NUM"),
        ],
    )
    created = create_field_mapping(body)

    package_response = create_mapping_artifact_package(
        created["report"]["mapping_id"],
        ArtifactPackageRequestBody(
            source_records=[
                {"VENDOR_NUM": "SUP-200", "INVOICE_NUM": "INV-200"},
            ]
        ),
    )

    assert package_response["status"] == "created"
    assert package_response["package"]["manifest"]["source_record_count"] == 1
    assert any(
        file["name"] == "ApInvoicesInterface.csv"
        for file in package_response["package"]["files"]
    )


def test_mapping_api_validates_artifact_package(tmp_path, monkeypatch) -> None:
    packages_dir = tmp_path / "packages"
    monkeypatch.setattr(api_module, "_mapping_repository", FieldMappingRepository(tmp_path / "mappings"))
    monkeypatch.setattr(
        api_module,
        "_artifact_package_builder",
        MigrationArtifactPackageBuilder(packages_dir),
    )
    monkeypatch.setattr(
        api_module,
        "_package_validator",
        MigrationPackageValidator(packages_dir=packages_dir, reports_dir=tmp_path / "validation"),
    )
    created = create_field_mapping(
        FieldMappingRequestBody(
            project_name="Validate API Package",
            source="EBS",
            module="GL",
            source_fields=[SourceFieldInput(name="LEDGER_NAME")],
        )
    )
    package_response = create_mapping_artifact_package(
        created["report"]["mapping_id"],
        ArtifactPackageRequestBody(source_records=[{"LEDGER_NAME": "Vision Ledger"}]),
    )

    validation_response = validate_migration_package(
        package_response["package"]["package_id"]
    )

    assert validation_response["status"] == "passed"
    assert validation_response["validation"]["summary"]["failed_count"] == 0
