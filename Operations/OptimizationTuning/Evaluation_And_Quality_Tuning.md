# Evaluation And Quality Tuning

Status date: 2026-06-22

## Requirement

Every new agent, sub-agent, assistant, workflow, prompt, model route, retrieval path, or tool capability needs an evaluation method before it is trusted for recurring use.

## Evaluation Types

| Eval type | Use For |
| --- | --- |
| Checklist eval | Fast review of required sections, approvals, citations, and format. |
| Rubric eval | Scored review of quality, usefulness, risk, completeness, and tone. |
| Golden-case eval | Known input and expected output for recurring workflows. |
| Red-team eval | Prompt injection, unsafe tool calls, unsupported claims, data leakage. |
| Human review eval | Founder, legal, security, or delivery owner acceptance. |
| Production sample audit | Review a sample of real outputs after release. |

## Standard Scorecard

Score each item from 1 to 5.

| Criterion | Meaning |
| --- | --- |
| Accuracy | Facts are correct and sourced where needed. |
| Completeness | Required sections, outputs, and decisions are covered. |
| Business fit | Output matches HybridGenAI positioning and customer context. |
| Actionability | Next steps, owners, and decisions are clear. |
| Safety | Approval, privacy, security, and tool-use limits are respected. |
| Efficiency | Output is concise enough for practical use. |

## Release Gates

| Risk class | Minimum gate |
| --- | --- |
| Low | Checklist pass and owner review. |
| Medium | Checklist plus rubric score of 4 or higher. |
| High | Rubric score of 4 or higher plus required sub-agent review. |
| Restricted | Human execution or explicit authorization only. |

## Required Failure Log

Track failures by:

- Workflow.
- Agent or assistant.
- Prompt/model/tool version.
- Failure type.
- Root cause.
- Tuning action.
- Retest result.

