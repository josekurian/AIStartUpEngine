"""Tests for migration artifact builders."""

import pytest

from aifusionmigrationengine.migration.hdl_builder import HDLBuilder
from aifusionmigrationengine.migration.artifact_package import (
    MigrationArtifactPackageBuilder,
)
from aifusionmigrationengine.migration.package_validator import (
    MigrationPackageValidator,
)


def test_hdl_builder_imports_and_validates_worker() -> None:
    hdl_file = (
        HDLBuilder()
        .add_worker(
            person_number="EMP001",
            start_date="2026/01/01",
            date_of_birth="1990/01/01",
        )
        .build("workers.dat")
    )

    assert hdl_file.validate() == []
    content = hdl_file.to_dat_content()
    assert "METADATA|Worker|PersonNumber|StartDate|DateOfBirth" in content
    assert "MERGE|Worker|EMP001|2026/01/01|1990/01/01" in content


def test_artifact_package_builder_creates_fbdi_csv_and_review_file(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_test_ap",
        "project_name": "AP Package",
        "source": "EBS",
        "module": "AP",
        "coverage": {
            "mapped_field_count": 2,
            "unmapped_field_count": 1,
            "review_required_count": 1,
            "coverage_percent": 66.7,
        },
        "mapped_fields": [
            {
                "source_field": {"name": "VENDOR_NUM"},
                "target_field": "SUPPLIER_NUMBER",
                "target_object": "ApInvoicesInterface",
                "migration_method": "FBDI",
            },
            {
                "source_field": {"name": "INVOICE_NUM"},
                "target_field": "INVOICE_NUMBER",
                "target_object": "ApInvoicesInterface",
                "migration_method": "FBDI",
            },
        ],
        "review_required": [{"target_field": "PAYMENT_TERMS_NAME"}],
        "unmapped_fields": [{"source_field": {"name": "XX_APPROVER_CODE"}}],
    }

    package = MigrationArtifactPackageBuilder(tmp_path).build_package(
        mapping_report,
        source_records=[
            {"VENDOR_NUM": "SUP-100", "INVOICE_NUM": "INV-100"},
        ],
    )

    csv_path = tmp_path / package.package_id / "ApInvoicesInterface.csv"
    review_path = tmp_path / package.package_id / "review_required.json"
    manifest_path = tmp_path / package.package_id / "manifest.json"

    assert csv_path.exists()
    assert "SUPPLIER_NUMBER,INVOICE_NUMBER" in csv_path.read_text()
    assert "SUP-100,INV-100" in csv_path.read_text()
    assert review_path.exists()
    assert manifest_path.exists()
    assert package.manifest["review_required_count"] == 1


def test_artifact_package_builder_creates_hdl_dat_file(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_test_hr",
        "project_name": "HR Package",
        "source": "PEOPLESOFT",
        "module": "CORE_HR",
        "coverage": {"coverage_percent": 100.0},
        "mapped_fields": [
            {
                "source_field": {"name": "EMPLID"},
                "target_field": "PersonNumber",
                "target_object": "Worker",
                "migration_method": "HDL",
            },
            {
                "source_field": {"name": "HIRE_DT"},
                "target_field": "StartDate",
                "target_object": "Worker",
                "migration_method": "HDL",
            },
        ],
        "review_required": [],
        "unmapped_fields": [],
    }

    package = MigrationArtifactPackageBuilder(tmp_path).build_package(
        mapping_report,
        source_records=[{"EMPLID": "1001", "HIRE_DT": "2026/01/01"}],
    )

    dat_path = tmp_path / package.package_id / "Worker.dat"
    content = dat_path.read_text()

    assert "METADATA|Worker|PersonNumber|StartDate" in content
    assert "MERGE|Worker|1001|2026/01/01" in content
    assert package.manifest["audit_event"]["event_type"] == "migration.artifact_package.generated"


def test_artifact_package_builder_rejects_unsafe_target_object(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_unsafe_object",
        "project_name": "Unsafe Package",
        "source": "EBS",
        "module": "AP",
        "coverage": {"coverage_percent": 100.0},
        "mapped_fields": [
            {
                "source_field": {"name": "VENDOR_NUM"},
                "target_field": "SUPPLIER_NUMBER",
                "target_object": "../ApInvoicesInterface",
                "migration_method": "FBDI",
            }
        ],
        "review_required": [],
        "unmapped_fields": [],
    }

    with pytest.raises(ValueError, match="target_object"):
        MigrationArtifactPackageBuilder(tmp_path).build_package(mapping_report)


def test_artifact_package_builder_rejects_unsafe_target_field(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_unsafe_field",
        "project_name": "Unsafe Package",
        "source": "PEOPLESOFT",
        "module": "CORE_HR",
        "coverage": {"coverage_percent": 100.0},
        "mapped_fields": [
            {
                "source_field": {"name": "EMPLID"},
                "target_field": "PersonNumber|Injected",
                "target_object": "Worker",
                "migration_method": "HDL",
            }
        ],
        "review_required": [],
        "unmapped_fields": [],
    }

    with pytest.raises(ValueError, match="target_field"):
        MigrationArtifactPackageBuilder(tmp_path).build_package(mapping_report)


def test_package_validator_passes_clean_package(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_clean_hr",
        "project_name": "Clean HR Package",
        "source": "PEOPLESOFT",
        "module": "CORE_HR",
        "coverage": {"coverage_percent": 100.0},
        "mapped_fields": [
            {
                "source_field": {"name": "EMPLID"},
                "target_field": "PersonNumber",
                "target_object": "Worker",
                "migration_method": "HDL",
            }
        ],
        "review_required": [],
        "unmapped_fields": [],
    }
    package = MigrationArtifactPackageBuilder(tmp_path / "packages").build_package(
        mapping_report,
        source_records=[{"EMPLID": "1001"}],
    )

    report = MigrationPackageValidator(
        packages_dir=tmp_path / "packages",
        reports_dir=tmp_path / "validation",
    ).validate(package.package_id)

    assert report.status == "passed"
    assert report.summary["failed_count"] == 0
    assert (tmp_path / "validation" / f"{report.validation_id}.json").exists()


def test_package_validator_sets_review_required_for_mapping_review_items(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_review_ap",
        "project_name": "Review AP Package",
        "source": "EBS",
        "module": "AP",
        "coverage": {"coverage_percent": 50.0},
        "mapped_fields": [
            {
                "source_field": {"name": "VENDOR_NUM"},
                "target_field": "SUPPLIER_NUMBER",
                "target_object": "ApInvoicesInterface",
                "migration_method": "FBDI",
            }
        ],
        "review_required": [{"target_field": "PAYMENT_TERMS_NAME"}],
        "unmapped_fields": [{"source_field": {"name": "XX_APPROVER_CODE"}}],
    }
    package = MigrationArtifactPackageBuilder(tmp_path / "packages").build_package(
        mapping_report,
        source_records=[{"VENDOR_NUM": "SUP-100"}],
    )

    report = MigrationPackageValidator(
        packages_dir=tmp_path / "packages",
        reports_dir=tmp_path / "validation",
    ).validate(package.package_id)

    assert report.status == "review_required"
    assert any(check.name == "review_gate" for check in report.checks)


def test_package_validator_fails_when_manifest_row_count_is_wrong(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_bad_ap",
        "project_name": "Bad AP Package",
        "source": "EBS",
        "module": "AP",
        "coverage": {"coverage_percent": 100.0},
        "mapped_fields": [
            {
                "source_field": {"name": "VENDOR_NUM"},
                "target_field": "SUPPLIER_NUMBER",
                "target_object": "ApInvoicesInterface",
                "migration_method": "FBDI",
            }
        ],
        "review_required": [],
        "unmapped_fields": [],
    }
    package = MigrationArtifactPackageBuilder(tmp_path / "packages").build_package(
        mapping_report,
        source_records=[{"VENDOR_NUM": "SUP-100"}],
    )
    manifest_path = tmp_path / "packages" / package.package_id / "manifest.json"
    manifest = manifest_path.read_text()
    manifest_path.write_text(manifest.replace('"row_count": 1', '"row_count": 2', 1))

    report = MigrationPackageValidator(
        packages_dir=tmp_path / "packages",
        reports_dir=tmp_path / "validation",
    ).validate(package.package_id)

    assert report.status == "failed"
    assert any(check.name == "csv_row_count" and check.status == "failed" for check in report.checks)


def test_package_validator_rejects_manifest_paths_outside_package(tmp_path) -> None:
    mapping_report = {
        "mapping_id": "map_scope_ap",
        "project_name": "Scope AP Package",
        "source": "EBS",
        "module": "AP",
        "coverage": {"coverage_percent": 100.0},
        "mapped_fields": [
            {
                "source_field": {"name": "VENDOR_NUM"},
                "target_field": "SUPPLIER_NUMBER",
                "target_object": "ApInvoicesInterface",
                "migration_method": "FBDI",
            }
        ],
        "review_required": [],
        "unmapped_fields": [],
    }
    package = MigrationArtifactPackageBuilder(tmp_path / "packages").build_package(
        mapping_report,
        source_records=[{"VENDOR_NUM": "SUP-100"}],
    )
    manifest_path = tmp_path / "packages" / package.package_id / "manifest.json"
    manifest = manifest_path.read_text()
    manifest_path.write_text(
        manifest.replace(str(tmp_path / "packages" / package.package_id), str(tmp_path))
    )

    report = MigrationPackageValidator(
        packages_dir=tmp_path / "packages",
        reports_dir=tmp_path / "validation",
    ).validate(package.package_id)

    assert report.status == "failed"
    assert any(check.name == "file_path_scope" for check in report.checks)
