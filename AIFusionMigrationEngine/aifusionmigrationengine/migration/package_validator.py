"""Validation for generated migration artifact packages."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


SAFE_PACKAGE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")


@dataclass(frozen=True)
class ValidationCheck:
    name: str
    status: str
    severity: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "severity": self.severity,
            "message": self.message,
            "details": self.details,
        }


@dataclass
class ValidationReport:
    validation_id: str
    package_id: str
    status: str
    generated_at: str
    report_path: str
    summary: dict[str, Any]
    checks: list[ValidationCheck]
    audit_event: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "validation_id": self.validation_id,
            "package_id": self.package_id,
            "status": self.status,
            "generated_at": self.generated_at,
            "report_path": self.report_path,
            "summary": self.summary,
            "checks": [check.to_dict() for check in self.checks],
            "audit_event": self.audit_event,
        }


class MigrationPackageValidator:
    """Validates package manifests, file presence, and starter artifact row counts."""

    def __init__(
        self,
        packages_dir: str | Path | None = None,
        reports_dir: str | Path | None = None,
    ) -> None:
        self.packages_dir = Path(packages_dir) if packages_dir else self._default_packages_dir()
        self.reports_dir = Path(reports_dir) if reports_dir else self._default_reports_dir()

    def validate(self, package_id: str) -> ValidationReport:
        if not SAFE_PACKAGE_ID_PATTERN.match(package_id):
            raise ValueError("Invalid package_id.")

        generated_at = datetime.now(UTC).isoformat()
        package_path = self.packages_dir / package_id
        manifest_path = package_path / "manifest.json"
        checks: list[ValidationCheck] = []

        if not package_path.exists():
            checks.append(
                ValidationCheck(
                    name="package_directory_exists",
                    status="failed",
                    severity="error",
                    message="Package directory does not exist.",
                    details={"package_path": str(package_path)},
                )
            )
            return self._persist_report(package_id, generated_at, checks, {})

        if not manifest_path.exists():
            checks.append(
                ValidationCheck(
                    name="manifest_exists",
                    status="failed",
                    severity="error",
                    message="Package manifest is missing.",
                    details={"manifest_path": str(manifest_path)},
                )
            )
            return self._persist_report(package_id, generated_at, checks, {})

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        checks.append(
            ValidationCheck(
                name="manifest_exists",
                status="passed",
                severity="info",
                message="Package manifest found.",
                details={"manifest_path": str(manifest_path)},
            )
        )

        declared_files = manifest.get("files", [])
        if not declared_files:
            checks.append(
                ValidationCheck(
                    name="manifest_declares_files",
                    status="failed",
                    severity="error",
                    message="Manifest does not declare package files.",
                )
            )
        else:
            checks.append(
                ValidationCheck(
                    name="manifest_declares_files",
                    status="passed",
                    severity="info",
                    message="Manifest declares package files.",
                    details={"declared_file_count": len(declared_files)},
                )
            )

        for file_entry in declared_files:
            checks.extend(self._validate_file(file_entry, package_path))

        review_required_count = int(manifest.get("review_required_count", 0) or 0)
        if review_required_count:
            checks.append(
                ValidationCheck(
                    name="review_gate",
                    status="review_required",
                    severity="warning",
                    message="Package has mapping items that require human review.",
                    details={"review_required_count": review_required_count},
                )
            )
        else:
            checks.append(
                ValidationCheck(
                    name="review_gate",
                    status="passed",
                    severity="info",
                    message="No mapping review blockers recorded.",
                )
            )

        return self._persist_report(package_id, generated_at, checks, manifest)

    def _validate_file(self, file_entry: dict[str, Any], package_path: Path) -> list[ValidationCheck]:
        raw_path = str(file_entry.get("path", ""))
        path = Path(raw_path)
        if not path.is_absolute():
            path = package_path / path
        try:
            path.resolve().relative_to(package_path.resolve())
        except ValueError:
            return [
                ValidationCheck(
                    name="file_path_scope",
                    status="failed",
                    severity="error",
                    message="Declared package file path is outside the package directory.",
                    details={"path": str(path), "package_path": str(package_path)},
                )
            ]
        artifact_type = str(file_entry.get("artifact_type", ""))
        expected_rows = int(file_entry.get("row_count", 0) or 0)
        checks: list[ValidationCheck] = []

        if not path.exists():
            return [
                ValidationCheck(
                    name="file_exists",
                    status="failed",
                    severity="error",
                    message="Declared package file is missing.",
                    details={"path": str(path), "artifact_type": artifact_type},
                )
            ]

        checks.append(
            ValidationCheck(
                name="file_exists",
                status="passed",
                severity="info",
                message="Declared package file exists.",
                details={"path": str(path), "artifact_type": artifact_type},
            )
        )

        if artifact_type == "CSV":
            checks.append(self._validate_csv(path, expected_rows))
        elif artifact_type == "HDL_DAT":
            checks.append(self._validate_hdl(path, expected_rows))
        elif artifact_type == "REVIEW_JSON":
            checks.append(self._validate_review_json(path, expected_rows))

        return checks

    def _validate_csv(self, path: Path, expected_rows: int) -> ValidationCheck:
        with path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            headers = reader.fieldnames or []
        if not headers:
            return ValidationCheck(
                name="csv_structure",
                status="failed",
                severity="error",
                message="CSV artifact has no header row.",
                details={"path": str(path)},
            )
        if len(rows) != expected_rows:
            return ValidationCheck(
                name="csv_row_count",
                status="failed",
                severity="error",
                message="CSV row count does not match manifest.",
                details={"path": str(path), "expected": expected_rows, "actual": len(rows)},
            )
        return ValidationCheck(
            name="csv_row_count",
            status="passed",
            severity="info",
            message="CSV row count matches manifest.",
            details={"path": str(path), "expected": expected_rows, "actual": len(rows)},
        )

    def _validate_hdl(self, path: Path, expected_rows: int) -> ValidationCheck:
        lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line]
        metadata_rows = [line for line in lines if line.startswith("METADATA|")]
        data_rows = [line for line in lines if not line.startswith("METADATA|")]
        if not metadata_rows:
            return ValidationCheck(
                name="hdl_structure",
                status="failed",
                severity="error",
                message="HDL artifact has no METADATA row.",
                details={"path": str(path)},
            )
        if len(data_rows) != expected_rows:
            return ValidationCheck(
                name="hdl_row_count",
                status="failed",
                severity="error",
                message="HDL row count does not match manifest.",
                details={"path": str(path), "expected": expected_rows, "actual": len(data_rows)},
            )
        return ValidationCheck(
            name="hdl_row_count",
            status="passed",
            severity="info",
            message="HDL row count matches manifest.",
            details={"path": str(path), "expected": expected_rows, "actual": len(data_rows)},
        )

    def _validate_review_json(self, path: Path, expected_rows: int) -> ValidationCheck:
        data = json.loads(path.read_text(encoding="utf-8"))
        actual = len(data.get("review_required", []))
        if actual != expected_rows:
            return ValidationCheck(
                name="review_file_count",
                status="failed",
                severity="error",
                message="Review file count does not match manifest file entry.",
                details={"path": str(path), "expected": expected_rows, "actual": actual},
            )
        return ValidationCheck(
            name="review_file_count",
            status="passed",
            severity="info",
            message="Review file count matches manifest file entry.",
            details={"path": str(path), "expected": expected_rows, "actual": actual},
        )

    def _persist_report(
        self,
        package_id: str,
        generated_at: str,
        checks: list[ValidationCheck],
        manifest: dict[str, Any],
    ) -> ValidationReport:
        status = self._status_for(checks)
        validation_id = f"val_{package_id}"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        report_path = self.reports_dir / f"{validation_id}.json"
        summary = {
            "package_path": str(self.packages_dir / package_id),
            "check_count": len(checks),
            "failed_count": sum(1 for check in checks if check.status == "failed"),
            "review_required_count": sum(
                1 for check in checks if check.status == "review_required"
            ),
            "manifest_source_record_count": manifest.get("source_record_count", 0),
        }
        audit_event = {
            "event_type": "migration.package_validation.completed",
            "timestamp": generated_at,
            "package_id": package_id,
            "tool_intent": "starter_migration_artifact_validation",
            "policy_decision": "dry_run_validation",
            "validation_status": status,
        }
        report = ValidationReport(
            validation_id=validation_id,
            package_id=package_id,
            status=status,
            generated_at=generated_at,
            report_path=str(report_path),
            summary=summary,
            checks=checks,
            audit_event=audit_event,
        )
        report_path.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
        return report

    def _status_for(self, checks: list[ValidationCheck]) -> str:
        if any(check.status == "failed" for check in checks):
            return "failed"
        if any(check.status == "review_required" for check in checks):
            return "review_required"
        return "passed"

    def _default_packages_dir(self) -> Path:
        return Path(__file__).resolve().parents[2] / "artifacts" / "migration_packages"

    def _default_reports_dir(self) -> Path:
        return Path(__file__).resolve().parents[2] / "artifacts" / "validation_reports"
