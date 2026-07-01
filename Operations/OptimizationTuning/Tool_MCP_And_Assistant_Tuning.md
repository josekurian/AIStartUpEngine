# Tool, MCP, And Assistant Tuning

Status date: 2026-06-22

## Requirement

Every tool, MCP server, connector, and AI assistant must have a defined purpose, allowed actions, blocked actions, approval class, audit behavior, and owner.

## Tool Classes

| Class | Examples | Default approval |
| --- | --- | --- |
| Read-only | Search docs, read CRM records, list files, fetch public sources. | No approval unless sensitive data is involved. |
| Draft-only | Draft email, prepare proposal, create approval packet. | Human approval before external use. |
| Write-capable | Send email, update CRM, create task, publish content. | Human approval required. |
| Financial/legal/HR | Invoice, contract, employment, vendor spend. | Human execution or explicit authorization only. |
| Production/customer-system | Deploy, modify live customer data, change integration config. | Restricted unless separately approved. |

## Assistant Types

| Assistant | Purpose |
| --- | --- |
| Sales Assistant | Prepare account notes, outreach drafts, follow-up reminders. |
| Delivery Assistant | Prepare discovery notes, implementation tasks, test evidence. |
| Proposal Assistant | Format proposals, SOWs, assumptions, and approval packets. |
| Security Assistant | Prepare questionnaire drafts and control evidence. |
| Knowledge Assistant | Retrieve, summarize, tag, and link workspace documents. |
| QA Assistant | Review outputs against scorecards and acceptance criteria. |

## Tuning Checklist

Before adding or exposing a tool:

1. Define the user-facing purpose.
2. Define allowed operations.
3. Define blocked operations.
4. Set dry-run default for write-like actions.
5. Add approval requirements.
6. Add logging and audit expectations.
7. Add failure and retry limits.
8. Add prompt-injection handling for external content.
9. Add an evaluation case that proves safe behavior.

## Required Sub-Agent Review

Use Tool Safety Sub-Agent for write-capable tools, Security Review Sub-Agent for customer or sensitive data, and Evaluation Sub-Agent before production activation.

