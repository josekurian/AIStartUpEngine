"""Mapping-driven migration artifact package generator."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


SAFE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")
SAFE_ARTIFACT_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")


@dataclass(frozen=True)
class ArtifactFile:
    name: str
    path: str
    artifact_type: str
    target_object: str
    row_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "path": self.path,
            "artifact_type": self.artifact_type,
            "target_object": self.target_object,
            "row_count": self.row_count,
        }


@dataclass
class ArtifactPackage:
    package_id: str
    mapping_id: str
    package_path: str
    generated_at: str
    files: list[ArtifactFile] = field(default_factory=list)
    manifest: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "package_id": self.package_id,
            "mapping_id": self.mapping_id,
            "package_path": self.package_path,
            "generated_at": self.generated_at,
            "files": [file.to_dict() for file in self.files],
            "manifest": self.manifest,
        }


class MigrationArtifactPackageBuilder:
    """Builds starter migration artifacts from a persisted field mapping."""

    def __init__(self, base_dir: str | Path | None = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else self._default_base_dir()

    def build_package(
        self,
        mapping_report: dict[str, Any],
        source_records: list[dict[str, Any]] | None = None,
    ) -> ArtifactPackage:
        mapping_id = str(mapping_report.get("mapping_id", ""))
        if not SAFE_ID_PATTERN.match(mapping_id):
            raise ValueError("Invalid mapping report id.")

        source_records = source_records or []
        generated_at = datetime.now(UTC).isoformat()
        package_id = f"pkg_{mapping_id}"
        package_path = self.base_dir / package_id
        package_path.mkdir(parents=True, exist_ok=True)

        mapped_fields = mapping_report.get("mapped_fields", [])
        files: list[ArtifactFile] = []
        for (method, target_object), fields in self._group_fields(mapped_fields).items():
            self._validate_artifact_token(target_object, "target_object")
            for field in fields:
                self._validate_artifact_token(str(field.get("target_field", "")), "target_field")
            if method == "HDL":
                files.append(
                    self._write_hdl_file(package_path, target_object, fields, source_records)
                )
            else:
                files.append(
                    self._write_csv_file(package_path, target_object, fields, source_records)
                )

        review_file = self._write_review_file(package_path, mapping_report)
        files.append(review_file)

        manifest = {
            "package_id": package_id,
            "mapping_id": mapping_id,
            "project_name": mapping_report.get("project_name"),
            "source": mapping_report.get("source"),
            "module": mapping_report.get("module"),
            "generated_at": generated_at,
            "source_record_count": len(source_records),
            "artifact_count": len(files),
            "coverage": mapping_report.get("coverage", {}),
            "review_required_count": len(mapping_report.get("review_required", [])),
            "audit_event": {
                "event_type": "migration.artifact_package.generated",
                "timestamp": generated_at,
                "mapping_id": mapping_id,
                "tool_intent": "mapping_to_starter_migration_artifacts",
                "policy_decision": "dry_run_artifact_generation",
                "approval_state": (
                    "review_required"
                    if mapping_report.get("review_required")
                    else "not_required"
                ),
            },
            "files": [file.to_dict() for file in files],
        }
        manifest_path = package_path / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        return ArtifactPackage(
            package_id=package_id,
            mapping_id=mapping_id,
            package_path=str(package_path),
            generated_at=generated_at,
            files=files,
            manifest=manifest,
        )

    def _group_fields(
        self, mapped_fields: list[dict[str, Any]]
    ) -> dict[tuple[str, str], list[dict[str, Any]]]:
        grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for field in mapped_fields:
            method = str(field.get("migration_method", "FILE")).upper()
            target_object = str(field.get("target_object", "TargetObject"))
            grouped.setdefault((method, target_object), []).append(field)
        return grouped

    def _write_csv_file(
        self,
        package_path: Path,
        target_object: str,
        fields: list[dict[str, Any]],
        source_records: list[dict[str, Any]],
    ) -> ArtifactFile:
        headers = [str(field["target_field"]) for field in fields]
        path = package_path / f"{self._safe_filename(target_object)}.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader()
            for source_record in source_records:
                writer.writerow(self._target_row(fields, source_record))
        return ArtifactFile(
            name=path.name,
            path=str(path),
            artifact_type="CSV",
            target_object=target_object,
            row_count=len(source_records),
        )

    def _write_hdl_file(
        self,
        package_path: Path,
        target_object: str,
        fields: list[dict[str, Any]],
        source_records: list[dict[str, Any]],
    ) -> ArtifactFile:
        headers = [str(field["target_field"]) for field in fields]
        path = package_path / f"{self._safe_filename(target_object)}.dat"
        lines = [f"METADATA|{target_object}|" + "|".join(headers)]
        for source_record in source_records:
            row = self._target_row(fields, source_record)
            values = [str(row.get(header, "")) for header in headers]
            lines.append(f"MERGE|{target_object}|" + "|".join(values))
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return ArtifactFile(
            name=path.name,
            path=str(path),
            artifact_type="HDL_DAT",
            target_object=target_object,
            row_count=len(source_records),
        )

    def _write_review_file(
        self,
        package_path: Path,
        mapping_report: dict[str, Any],
    ) -> ArtifactFile:
        path = package_path / "review_required.json"
        review_payload = {
            "mapping_id": mapping_report.get("mapping_id"),
            "review_required": mapping_report.get("review_required", []),
            "unmapped_fields": mapping_report.get("unmapped_fields", []),
        }
        path.write_text(json.dumps(review_payload, indent=2), encoding="utf-8")
        return ArtifactFile(
            name=path.name,
            path=str(path),
            artifact_type="REVIEW_JSON",
            target_object="review_required",
            row_count=len(review_payload["review_required"]),
        )

    def _target_row(
        self,
        fields: list[dict[str, Any]],
        source_record: dict[str, Any],
    ) -> dict[str, Any]:
        row: dict[str, Any] = {}
        for field in fields:
            source_field = field.get("source_field", {})
            source_name = str(source_field.get("name", ""))
            target_name = str(field.get("target_field", ""))
            row[target_name] = source_record.get(source_name, "")
        return row

    def _safe_filename(self, value: str) -> str:
        return re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("_") or "artifact"

    def _validate_artifact_token(self, value: str, field_name: str) -> None:
        if not value or not SAFE_ARTIFACT_TOKEN_PATTERN.match(value):
            raise ValueError(f"Invalid migration artifact {field_name}.")

    def _default_base_dir(self) -> Path:
        return Path(__file__).resolve().parents[2] / "artifacts" / "migration_packages"
