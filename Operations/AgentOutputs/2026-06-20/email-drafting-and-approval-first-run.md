# Agent Output Template

## Summary

- Email Drafting and Approval workflow is active for Week 1.
- A starter Oracle AI Automation Assessment intro email has been drafted for founder review.
- The draft is not approved for sending until the approval queue record is completed.
- No pricing, legal terms, security claims, or customer-specific commitments are included.

## Task

| Field | Value |
| --- | --- |
| Request | Start Email Drafting and Approval workflow |
| Agent | Email Drafting and Approval Agent |
| Workflow | Email Drafting and Approval |
| Date | 2026-06-20 |
| Human approver needed | Yes |
| Approval class | Medium |

## Inputs Reviewed

| Source | Type | Notes |
| --- | --- | --- |
| `Sales/Website_Copy.md` | Approved positioning | Used for company and offer language. |
| `BusinessPlan/Oracle_AI_Automation_Startup_Implementation_Plan.md` | Business plan | Used for assessment and pilot context. |
| `Operations/Workflows/Startup_AI_Workflows.md` | Runbook | Used for workflow steps and approval requirements. |
| `Operations/Approvals/Queue/2026-06-20-oracle-ai-assessment-intro-email.md` | Approval record | Draft approval packet for external send. |

## Output

### Subject Line Options

1. Oracle Fusion AI automation assessment
2. Reducing manual Oracle workflow effort
3. Quick question on Oracle back-office automation

### Draft Email

Hi [First Name],

I am reaching out from HybridGenAI. We help Oracle Fusion teams identify finance, HR, procurement, reporting, and document-heavy workflows where secure AI agents can reduce manual work while keeping human approval and audit controls in place.

We are offering a short Oracle AI Automation Assessment to identify the top workflows that could be piloted safely in 90 days.

Would it be useful to compare notes on where your team is seeing the most manual effort around Oracle workflows?

Best,

[Sender Name]

### Approval Packet

| Item | Review Need |
| --- | --- |
| Recipient fit | Confirm recipient owns or influences Oracle Fusion, shared services, finance transformation, HR transformation, procurement, reporting, or enterprise automation. |
| Claim wording | Confirm the company positioning is acceptable for external use. |
| Next step | Confirm whether the ask should be a discovery call, assessment discussion, or partner conversation. |
| Send window | Choose date and time after approval. |

## Facts

- External email sends require human approval.
- The current starter draft does not include pricing, timelines, legal terms, or customer-specific claims.
- The approval record is stored in the shared approval queue.

## Assumptions

- The initial use case is an introductory sales email to a prospective Oracle Fusion buyer.
- The sender name and recipient context will be added before approval.

## Risks and Open Questions

| Item | Owner | Recommended next step |
| --- | --- | --- |
| Recipient context missing | Sales lead | Add target name, company, role, and relevant Oracle trigger before approval. |
| Claim may need tighter industry language | Founder | Review against preferred positioning before sending. |

## Recommended Human Decision

Do not send yet. Add recipient context, then approve, edit, reject, or defer in `Operations/Approvals/Queue/2026-06-20-oracle-ai-assessment-intro-email.md`.

## Follow-Up Actions

| Action | Owner | Due date | Status |
| --- | --- | --- | --- |
| Add recipient and company context | Sales lead | 2026-06-21 | Open |
| Review approval packet | Founder | 2026-06-21 | Open |
| Log send outcome after approval | Email Drafting and Approval Agent | After send | Pending |

