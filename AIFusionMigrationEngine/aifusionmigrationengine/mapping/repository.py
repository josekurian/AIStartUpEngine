"""File-backed repository for field mapping reports."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from aifusionmigrationengine.mapping.field_mapper import FieldMappingReport


MAPPING_ID_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")


@dataclass(frozen=True)
class MappingReportSummary:
    mapping_id: str
    project_name: str
    source: str
    module: str
    generated_at: str
    mapped_field_count: int
    unmapped_field_count: int
    review_required_count: int
    coverage_percent: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "mapping_id": self.mapping_id,
            "project_name": self.project_name,
            "source": self.source,
            "module": self.module,
            "generated_at": self.generated_at,
            "mapped_field_count": self.mapped_field_count,
            "unmapped_field_count": self.unmapped_field_count,
            "review_required_count": self.review_required_count,
            "coverage_percent": self.coverage_percent,
        }


class FieldMappingRepository:
    """Stores mapping reports as JSON artifacts for downstream migration steps."""

    def __init__(self, base_dir: str | Path | None = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else self._default_base_dir()

    def save(self, report: FieldMappingReport) -> dict[str, Any]:
        self.base_dir.mkdir(parents=True, exist_ok=True)
        path = self._path_for(report.mapping_id)
        data = report.to_dict()
        data["artifact_path"] = str(path)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return data

    def list_reports(self) -> list[dict[str, Any]]:
        if not self.base_dir.exists():
            return []

        summaries: list[MappingReportSummary] = []
        for path in sorted(self.base_dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                summaries.append(self._summary_from_data(data))
            except (OSError, json.JSONDecodeError, KeyError, TypeError):
                continue

        return [
            summary.to_dict()
            for summary in sorted(
                summaries,
                key=lambda item: item.generated_at,
                reverse=True,
            )
        ]

    def get(self, mapping_id: str) -> dict[str, Any] | None:
        path = self._path_for(mapping_id)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def _path_for(self, mapping_id: str) -> Path:
        if not MAPPING_ID_PATTERN.match(mapping_id):
            raise ValueError("Invalid mapping_id.")
        return self.base_dir / f"{mapping_id}.json"

    def _summary_from_data(self, data: dict[str, Any]) -> MappingReportSummary:
        coverage = data.get("coverage", {})
        return MappingReportSummary(
            mapping_id=data["mapping_id"],
            project_name=data.get("project_name", ""),
            source=data.get("source", ""),
            module=data.get("module", ""),
            generated_at=data.get("generated_at", ""),
            mapped_field_count=int(coverage.get("mapped_field_count", 0)),
            unmapped_field_count=int(coverage.get("unmapped_field_count", 0)),
            review_required_count=int(coverage.get("review_required_count", 0)),
            coverage_percent=float(coverage.get("coverage_percent", 0.0)),
        )

    def _default_base_dir(self) -> Path:
        return Path(__file__).resolve().parents[2] / "artifacts" / "mappings"
