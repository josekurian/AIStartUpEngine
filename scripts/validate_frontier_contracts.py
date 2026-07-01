#!/usr/bin/env python3
"""Validate OpenAI Frontier assistant/action contract drafts.

This is intentionally local and static. It does not call live services, does
not validate credentials, and does not prove runtime authorization. It catches
schema hygiene issues before a GPT Action or MCP draft is promoted for review.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover - environment guard
    raise SystemExit("PyYAML is required. Install with: python3 -m pip install pyyaml") from exc


HTTP_METHODS = {"get", "post", "put", "patch", "delete"}
OPERATION_ID_PATTERN = re.compile(r"^[a-z][A-Za-z0-9]*$")


class ContractIssue:
    def __init__(self, path: Path, message: str) -> None:
        self.path = path
        self.message = message

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


def validate_openapi(path: Path, spec: dict[str, Any]) -> tuple[set[str], list[ContractIssue]]:
    issues: list[ContractIssue] = []
    operation_ids: set[str] = set()

    if spec.get("openapi") != "3.1.0":
        issues.append(ContractIssue(path, "openapi must be 3.1.0"))

    security = spec.get("security")
    if not security:
        issues.append(ContractIssue(path, "top-level security requirement is missing"))

    components = spec.get("components") or {}
    security_schemes = components.get("securitySchemes") or {}
    if "bearerAuth" not in security_schemes:
        issues.append(ContractIssue(path, "components.securitySchemes.bearerAuth is missing"))

    paths = spec.get("paths") or {}
    if not paths:
        issues.append(ContractIssue(path, "paths is empty"))

    for route, route_item in paths.items():
        if not isinstance(route_item, dict):
            issues.append(ContractIssue(path, f"{route}: path item must be a mapping"))
            continue
        declared_path_params = set(re.findall(r"{([^}]+)}", route))
        for method, operation in route_item.items():
            if method not in HTTP_METHODS:
                continue
            location = f"{method.upper()} {route}"
            if not isinstance(operation, dict):
                issues.append(ContractIssue(path, f"{location}: operation must be a mapping"))
                continue

            operation_id = operation.get("operationId")
            if not operation_id:
                issues.append(ContractIssue(path, f"{location}: operationId is missing"))
            elif not OPERATION_ID_PATTERN.match(str(operation_id)):
                issues.append(
                    ContractIssue(
                        path,
                        f"{location}: operationId '{operation_id}' must be lowerCamelCase",
                    )
                )
            else:
                operation_ids.add(str(operation_id))

            for field in ("summary", "description"):
                if not operation.get(field):
                    issues.append(ContractIssue(path, f"{location}: {field} is missing"))

            if not operation.get("tags"):
                issues.append(ContractIssue(path, f"{location}: tags are missing"))

            if method in {"post", "put", "patch"} and "requestBody" not in operation:
                issues.append(ContractIssue(path, f"{location}: requestBody is missing"))

            parameters = operation.get("parameters") or []
            has_tenant_param = any(
                isinstance(param, dict)
                and (
                    param.get("$ref") == "#/components/parameters/TenantId"
                    or param.get("name") == "tenantId"
                )
                for param in parameters
            )
            if not has_tenant_param:
                issues.append(ContractIssue(path, f"{location}: TenantId parameter is missing"))

            explicit_path_params = {
                str(param.get("name"))
                for param in parameters
                if isinstance(param, dict) and param.get("in") == "path"
            }
            missing_path_params = declared_path_params - explicit_path_params
            if missing_path_params:
                issues.append(
                    ContractIssue(
                        path,
                        f"{location}: missing path parameter definitions: {sorted(missing_path_params)}",
                    )
                )

            responses = operation.get("responses") or {}
            for status in ("200", "401", "403"):
                if status not in responses:
                    issues.append(ContractIssue(path, f"{location}: response {status} is missing"))
            if method == "post" and "400" not in responses:
                issues.append(ContractIssue(path, f"{location}: response 400 is missing"))

    schema_issues = validate_strict_object_schemas(path, spec)
    issues.extend(schema_issues)
    return operation_ids, issues


def validate_strict_object_schemas(path: Path, node: Any, trail: str = "$") -> list[ContractIssue]:
    issues: list[ContractIssue] = []
    if isinstance(node, dict):
        if node.get("type") == "object":
            if node.get("additionalProperties") is not False:
                issues.append(
                    ContractIssue(
                        path,
                        f"{trail}: object schema must set additionalProperties: false",
                    )
                )
            if "required" not in node:
                issues.append(ContractIssue(path, f"{trail}: object schema must define required"))
        for key, value in node.items():
            issues.extend(validate_strict_object_schemas(path, value, f"{trail}.{key}"))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            issues.extend(validate_strict_object_schemas(path, value, f"{trail}[{index}]"))
    return issues


def validate_action_map(
    root: Path,
    map_path: Path,
    action_map: dict[str, Any],
    openapi_operation_ids: set[str],
) -> list[ContractIssue]:
    issues: list[ContractIssue] = []

    if action_map.get("schema_version") != "action_contract_map.v1":
        issues.append(ContractIssue(map_path, "schema_version must be action_contract_map.v1"))

    assistants = action_map.get("assistants") or []
    if not isinstance(assistants, list) or not assistants:
        issues.append(ContractIssue(map_path, "assistants list is missing"))
        return issues

    for entry in assistants:
        if not isinstance(entry, dict):
            issues.append(ContractIssue(map_path, "assistant entry must be a mapping"))
            continue

        label = str(entry.get("assistant") or "<unnamed>")
        file_value = entry.get("file")
        if not file_value:
            issues.append(ContractIssue(map_path, f"{label}: file is missing"))
            continue

        assistant_file = root / str(file_value)
        status = str(entry.get("status") or "")
        if not assistant_file.exists() and status != "planned_missing_spec":
            issues.append(ContractIssue(map_path, f"{label}: assistant file is missing: {file_value}"))
            continue

        for schema_ref in entry.get("schema_refs") or []:
            schema_path = root / str(schema_ref)
            if not schema_path.exists():
                issues.append(ContractIssue(map_path, f"{label}: schema_ref is missing: {schema_ref}"))

        allowed_ids = set(entry.get("allowed_operation_ids") or [])
        unknown_allowed = sorted(allowed_ids - openapi_operation_ids)
        if unknown_allowed:
            issues.append(
                ContractIssue(
                    map_path,
                    f"{label}: allowed_operation_ids not found in OpenAPI schemas: {unknown_allowed}",
                )
            )

        if assistant_file.exists():
            text = assistant_file.read_text(encoding="utf-8")
            missing_mentions = sorted(op for op in allowed_ids if f"`{op}`" not in text)
            if missing_mentions:
                issues.append(
                    ContractIssue(
                        assistant_file,
                        f"schema-backed operation IDs not listed in assistant doc: {missing_mentions}",
                    )
                )

            referenced_existing_ops = {
                op for op in openapi_operation_ids if f"`{op}`" in text
            }
            disallowed_refs = sorted(referenced_existing_ops - allowed_ids)
            if disallowed_refs:
                issues.append(
                    ContractIssue(
                        assistant_file,
                        f"references operation IDs not allowed for this assistant: {disallowed_refs}",
                    )
                )

    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("OpenAIFrontierOracleAgentArchitecture"),
        help="Frontier architecture root directory.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    openapi_dir = root / "schemas" / "openapi"
    action_map_path = root / "schemas" / "action-contract-map.yaml"

    issues: list[ContractIssue] = []
    all_operation_ids: set[str] = set()
    duplicate_operation_ids: set[str] = set()

    for openapi_path in sorted(openapi_dir.glob("*.yaml")):
        spec = load_yaml(openapi_path)
        operation_ids, spec_issues = validate_openapi(openapi_path, spec)
        duplicate_operation_ids |= all_operation_ids & operation_ids
        all_operation_ids |= operation_ids
        issues.extend(spec_issues)

    if duplicate_operation_ids:
        issues.append(
            ContractIssue(
                openapi_dir,
                f"duplicate operationId values: {sorted(duplicate_operation_ids)}",
            )
        )

    if not action_map_path.exists():
        issues.append(ContractIssue(action_map_path, "action contract map is missing"))
    else:
        action_map = load_yaml(action_map_path)
        issues.extend(validate_action_map(root, action_map_path, action_map, all_operation_ids))

    if issues:
        print("Frontier contract validation failed:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print(
        "Frontier contract validation passed: "
        f"{len(all_operation_ids)} OpenAPI operations checked."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
