#!/usr/bin/env python3
"""Validate required agent harness documentation across assistant specs."""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FRONTIER_ROOT = ROOT / "OpenAIFrontierOracleAgentArchitecture"
HARNESS_STANDARD = FRONTIER_ROOT / "docs/Agent_Harness_Standard.md"
ASSISTANTS_DIR = FRONTIER_ROOT / "assistants"

REQUIRED_LAYER_LABELS = [
    "Model layer",
    "Storage layer",
    "Encoding and retrieval layer",
    "Memory layer",
    "Semantic layer",
    "Agent loop layer",
    "Context engineering layer",
]

REQUIRED_STANDARD_PHRASES = [
    "agent = model + harness",
    "Required Harness Layers",
    "Default Agent Loop",
    "Memory Rules",
    "Release Gate",
]


def validate_standard() -> list[str]:
    issues: list[str] = []
    if not HARNESS_STANDARD.exists():
        return [f"{HARNESS_STANDARD}: file is missing"]
    text = HARNESS_STANDARD.read_text(encoding="utf-8")
    for phrase in REQUIRED_STANDARD_PHRASES:
        if phrase not in text:
            issues.append(f"{HARNESS_STANDARD}: missing phrase {phrase!r}")
    for label in REQUIRED_LAYER_LABELS:
        if label not in text:
            issues.append(f"{HARNESS_STANDARD}: missing layer {label!r}")
    return issues


def assistant_files() -> list[Path]:
    return [
        path
        for path in sorted(ASSISTANTS_DIR.glob("*.md"))
        if path.name != "Custom_GPT_Assistant_Strategy.md"
    ]


def validate_assistant(path: Path) -> list[str]:
    issues: list[str] = []
    text = path.read_text(encoding="utf-8")
    if "## Agent Harness Profile" not in text:
        issues.append(f"{path}: missing ## Agent Harness Profile")
    for label in REQUIRED_LAYER_LABELS:
        if f"- {label}:" not in text:
            issues.append(f"{path}: missing harness entry {label!r}")
    for phrase in ("trace", "approval", "source"):
        if phrase not in text.lower():
            issues.append(f"{path}: harness/spec should mention {phrase}")
    return issues


def main() -> int:
    issues = validate_standard()
    files = assistant_files()
    if not files:
        issues.append(f"{ASSISTANTS_DIR}: no assistant specs found")
    for path in files:
        issues.extend(validate_assistant(path))

    if issues:
        print("Agent harness validation failed:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print(f"Agent harness validation passed: {len(files)} assistant specs checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
