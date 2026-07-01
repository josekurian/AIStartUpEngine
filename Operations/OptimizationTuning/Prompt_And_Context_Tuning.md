# Prompt And Context Tuning

Status date: 2026-06-22

## Requirement

Prompt tuning must include agent role, task objective, source-of-truth context, required sub-agents, output format, approval rules, and quality checks.

## Prompt Layers

| Layer | Tune For |
| --- | --- |
| System role | Agent mission, boundaries, blocked actions. |
| Developer instructions | Workflow rules, approval gates, output standards. |
| User request | Immediate task, constraints, recipient, deadline. |
| Retrieval context | Approved source documents, research, customer notes. |
| Tool context | Allowed tools, dry-run state, audit requirements. |
| Output schema | Sections, tables, approval packet, citations. |
| Evaluation criteria | What makes the output acceptable. |

## Required Prompt Checks

Every production prompt must state:

- Which agent is acting.
- Which workflow is being followed.
- Which sub-agents must review the result.
- Which files or sources are authoritative.
- Which actions are blocked without human approval.
- Which output template is required.
- How to separate facts, assumptions, recommendations, and open questions.

## Tuning Levers

| Symptom | Likely tuning action |
| --- | --- |
| Output is generic | Add business-specific examples and approved source documents. |
| Output invents facts | Require citations and unknown markers. |
| Output is too long | Add target length and decision-focused format. |
| Output misses approval risk | Add approval class and risk checklist. |
| Output ignores tools | Add tool-use decision rules. |
| Output uses wrong tone | Add audience, channel, and approved language samples. |
| Output repeats context | Add deduplication and final-only output instruction. |

## Prompt Release Rule

No prompt becomes the default for customer-facing, financial, legal, security, HR, production, or external-send workflows until it passes evaluation and receives human approval.

