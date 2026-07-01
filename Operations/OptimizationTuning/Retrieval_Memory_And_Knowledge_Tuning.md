# Retrieval, Memory, And Knowledge Tuning

Status date: 2026-06-22

## Requirement

Agents must use approved workspace documents first, then approved external sources, then clearly labeled assumptions. Retrieval and memory changes require Knowledge Steward review.

## Local Embedding Rule

Use `nomic-embed-text` through local Ollama for approved local vectorization and retrieval indexes before using a paid embedding model. Route summarization of retrieved context to `llama3.1:latest` and extraction over retrieved chunks to `phi4:14b` when the work is internal-only and does not require a hosted capability.

## Knowledge Sources

| Source type | Use For | Tuning concern |
| --- | --- | --- |
| Workspace Markdown | Company truth, workflows, offers, architecture. | Keep current and linked. |
| Docs folder | Source document package and formal collateral. | Avoid stale or duplicate extracts. |
| Research briefs | Market, competitor, account, technical facts. | Capture date, URL, confidence. |
| Approval records | Audit trail for external and high-risk actions. | Preserve final decision and approver. |
| Customer notes | Discovery, delivery, support context. | Protect confidentiality. |
| Vector index | Fast retrieval over large text sets. | Chunk quality, permissions, freshness. |
| Memory | Repeated preferences, decisions, operating constraints. | Avoid storing secrets or sensitive customer data. |

## Tuning Actions

| Symptom | Action |
| --- | --- |
| Agent misses existing facts | Improve index coverage and source routing. |
| Agent cites stale facts | Add freshness review and dated source table. |
| Agent mixes assumptions with facts | Require fact/assumption/recommendation sections. |
| Agent retrieves irrelevant context | Improve chunking, metadata, and query rewriting. |
| Agent overuses memory | Prioritize current source documents over remembered context. |
| Workspace becomes hard to navigate | Add Knowledge Steward cleanup workflow. |

## Source Priority

1. Approved project files in this workspace.
2. Approved extracted source documents in `work_doc_extracts/`.
3. Current public primary sources with dates.
4. Reputable secondary sources with confidence labels.
5. Clearly marked assumptions.

## Required Review

Knowledge Steward review is required before:

- Changing canonical source-of-truth files.
- Adding large document sets to retrieval.
- Deleting, archiving, or replacing source files.
- Storing customer-specific or sensitive data in memory.
- Using retrieved claims in public or customer-facing artifacts.
