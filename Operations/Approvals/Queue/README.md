# Shared Approval Queue

Status date: June 20, 2026

Use this folder as the shared approval queue for all external sends, customer-facing artifacts, legal/security responses, pricing decisions, spend decisions, partner submissions, production actions, and restricted workflows.

Every approval record must use `Operations/Templates/Human_Approval_Record.md`.

## Queue Rules

- Create one Markdown file per approval request.
- Use the naming pattern `YYYY-MM-DD-approval-short-description.md`.
- Keep the status field current: Draft, Approved, Approved with edits, Rejected, or Deferred.
- Link the agent output, draft, or artifact being approved.
- Do not send external messages or make restricted commitments until the approval record is approved.

## Current Queue

| Approval ID | Date | Requesting agent | Workflow | Approval class | Status | Artifact |
| --- | --- | --- | --- | --- | --- | --- |
| APR-2026-06-20-001 | 2026-06-20 | Email Drafting and Approval Agent | Email Drafting and Approval | Medium | Draft | `Operations/Approvals/Queue/2026-06-20-oracle-ai-assessment-intro-email.md` |
| APR-2026-06-21-001 | 2026-06-21 | Email Drafting and Approval Agent | Target Account Research and Outreach | Medium | Draft | `Operations/Approvals/Queue/2026-06-21-first-10-target-account-outreach.md` |
| APR-2026-06-21-002 | 2026-06-21 | Chief of Staff Agent | Daily Startup Command Center | High | Draft | `Operations/Approvals/Queue/2026-06-21-startup-agent-operating-system-approval.md` |
