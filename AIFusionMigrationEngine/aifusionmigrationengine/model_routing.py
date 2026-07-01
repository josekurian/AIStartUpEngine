"""Local-first model routing policy for migration engine workflows."""

from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any


LOCAL_MODEL_BY_TASK: dict[str, str] = {
    "assessment": "phi4:14b",
    "extraction": "phi4:14b",
    "code": "phi4:14b",
    "reasoning": "phi4:14b",
    "mapping": "phi4:14b",
    "migration_summary": "llama3.1:latest",
    "run_report": "llama3.1:latest",
    "module_classification": "llama3.2:3b",
    "routing": "llama3.2:3b",
    "embedding": "nomic-embed-text",
}


class ModelRoutePolicyError(ValueError):
    """Raised when a requested model route violates local-first policy."""


@dataclass(frozen=True)
class ModelRouteDecision:
    """Audit-friendly model route selected for a workflow step."""

    provider: str
    model: str
    task_type: str
    execution_mode: str
    hosted_approval_required: bool
    hosted_approval_id: str | None
    fallback_reason: str | None
    selected_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def select_model_route(
    task_type: str,
    metadata: dict[str, Any] | None = None,
) -> ModelRouteDecision:
    """Select a model route and enforce hosted fallback approval.

    The migration engine does not call a model in the current assessment path,
    but every workflow still records the route that would be used for
    AI-assisted preparation. Local Ollama routes are selected by default.
    Hosted models are allowed only when metadata includes an explicit
    hosted approval id.
    """

    metadata = metadata or {}
    normalized_task = task_type.lower()
    execution_mode = str(
        metadata.get("execution_mode") or os.getenv("EXECUTION_MODE", "DRY_RUN")
    ).upper()
    route_request = metadata.get("model_route") or {}
    requested_provider = str(route_request.get("provider", "ollama")).lower()
    fallback_reason = route_request.get("fallback_reason")
    approval_id = route_request.get("hosted_approval_id")

    if requested_provider in {"hosted", "openai"}:
        if not approval_id:
            raise ModelRoutePolicyError(
                "Hosted model route requires model_route.hosted_approval_id."
            )
        return ModelRouteDecision(
            provider="hosted",
            model=str(route_request.get("model", "approved-hosted-model")),
            task_type=normalized_task,
            execution_mode=execution_mode,
            hosted_approval_required=True,
            hosted_approval_id=str(approval_id),
            fallback_reason=str(fallback_reason or "approved-hosted-route"),
            selected_at=datetime.now(UTC).isoformat(),
        )

    if (
        route_request.get("allow_hosted_fallback")
        and route_request.get("local_available") is False
    ):
        if not approval_id:
            raise ModelRoutePolicyError(
                "Hosted fallback requires model_route.hosted_approval_id when local_available is false."
            )
        return ModelRouteDecision(
            provider="hosted",
            model=str(route_request.get("model", "approved-hosted-model")),
            task_type=normalized_task,
            execution_mode=execution_mode,
            hosted_approval_required=True,
            hosted_approval_id=str(approval_id),
            fallback_reason=str(fallback_reason or "local-route-unavailable"),
            selected_at=datetime.now(UTC).isoformat(),
        )

    return ModelRouteDecision(
        provider="ollama",
        model=str(
            route_request.get("model")
            or LOCAL_MODEL_BY_TASK.get(normalized_task, "phi4:14b")
        ),
        task_type=normalized_task,
        execution_mode=execution_mode,
        hosted_approval_required=False,
        hosted_approval_id=None,
        fallback_reason=None,
        selected_at=datetime.now(UTC).isoformat(),
    )
