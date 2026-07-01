# Agent Implementation Backlog

Status date: June 20, 2026

## Build Priority

| Priority | Agent or Workflow | Why It Matters | Implementation Output |
| --- | --- | --- | --- |
| P0 | Human approval record | Prevents uncontrolled external commitments. | `Operations/Templates/Human_Approval_Record.md` |
| P0 | Email Drafting and Approval Agent | Immediate founder time savings and sales leverage. | Email workflow, approval packet, follow-up tracker. |
| P0 | Web Research Agent | Required for credible market, account, and partner work. | Research brief template and source table. |
| P0 | Market Research Agent | Keeps company focused on Oracle AI automation ICP. | ICP brief, competitor matrix, market assumptions log. |
| P0 | Chief of Staff Agent | Turns startup plan into daily execution. | Daily plan, blocker list, pending approval queue. |
| P0 | Optimization and Tuning Library | Makes agent, workflow, sub-agent, assistant, prompt, tool, retrieval, eval, cost, and governance tuning mandatory. | `Operations/OptimizationTuning/` |
| P1 | Sales Development Agent | Builds first 100 target accounts and outreach queue. | Account scoring model and outreach drafts. |
| P1 | Customer Discovery Agent | Standardizes discovery and paid assessment conversion. | Discovery agenda, call summary, opportunity score. |
| P1 | Proposal and SOW Agent | Speeds paid assessment and pilot proposals. | Proposal/SOW draft and risk packet. |
| P1 | Security and Governance Agent | Supports enterprise buyer trust. | Security questionnaire drafts and risk register. |
| P1 | Evaluation and QA Sub-Agent | Reviews agent outputs, workflow quality, prompt changes, and release readiness. | Scorecards, eval cases, failure log. |
| P1 | Tool Safety Sub-Agent | Reviews MCP, connector, assistant, and write-capable tool behavior before activation. | Tool safety checklist and approval packet. |
| P2 | Partner Program Agent | Supports Oracle/OpenAI/NVIDIA/cloud partner readiness. | Partner submission packet and tracker. |
| P2 | Content and Thought Leadership Agent | Builds credibility while sales pipeline develops. | Content calendar and publishing approval record. |
| P2 | Product Roadmap Agent | Converts repeated sales/delivery needs into platform backlog. | Roadmap recommendations and decision log. |
| P2 | Claims Review Sub-Agent | Prevents unsupported public, sales, partner, and proposal claims. | Claim/source checklist. |
| P3 | Recruiting and Vendor Agent | Useful when delivery capacity grows. | Role specs and vendor scorecards. |
| P3 | Knowledge Steward Agent | Keeps the operating system clean as artifacts grow. | Workspace index and document hygiene report. |

## 30-Day Activation Plan

### Week 1

- Create a shared approval queue using `Operations/Templates/Human_Approval_Record.md`.
- Use `Operations/Templates/Agent_Output_Template.md` for all agent-created artifacts.
- Start Daily Startup Command Center workflow.
- Start Email Drafting and Approval workflow.
- Start Web Research workflow.
- Use `Operations/OptimizationTuning/Optimization_Runbook.md` for any agent or workflow tuning request.

Week 1 completion evidence:

- Shared approval queue: `Operations/Approvals/Queue/README.md`
- First approval record: `Operations/Approvals/Queue/2026-06-20-oracle-ai-assessment-intro-email.md`
- Daily Startup Command Center first run: `Operations/AgentOutputs/2026-06-20/daily-startup-command-center-first-run.md`
- Email Drafting and Approval first run: `Operations/AgentOutputs/2026-06-20/email-drafting-and-approval-first-run.md`
- Web Research first run: `Operations/AgentOutputs/2026-06-20/web-research-first-run.md`

### Week 2

- Start Market Research and Positioning workflow.
- Create first competitor matrix.
- Create first ICP assumptions log.
- Draft first 10 target account research briefs.
- Draft first 10 outreach emails for human approval.

Week 2 completion evidence:

- Market Research and Positioning first run: `Operations/MarketResearch/2026-06-21-market-research-and-positioning-first-run.md`
- First competitor matrix: `Operations/MarketResearch/2026-06-21-competitor-matrix.md`
- First ICP assumptions log: `Operations/MarketResearch/2026-06-21-icp-assumptions-log.md`
- First 10 target account research briefs: `Operations/Sales/TargetAccounts/2026-06-21-first-10-target-account-briefs.md`
- First 10 outreach emails: `Operations/Sales/TargetAccounts/2026-06-21-first-10-outreach-emails.md`
- Outreach approval record: `Operations/Approvals/Queue/2026-06-21-first-10-target-account-outreach.md`

### Week 3

- Start Customer Discovery and Assessment workflow.
- Prepare discovery agenda and follow-up templates.
- Start Proposal, SOW, and Approval Package workflow.
- Create first reusable proposal outline for the Oracle AI Automation Assessment.

### Week 4

- Start Security, Legal, and Governance Review workflow.
- Start Partner Program Readiness workflow.
- Create public content calendar.
- Review workflow metrics and remove bottlenecks.
- Run the first Optimization and Tuning review across active agents, workflows, sub-agents, assistants, prompts, tools, retrieval, evals, cost, performance, and governance.

## Tooling Recommendations

| Need | Practical First Tooling | Later Upgrade |
| --- | --- | --- |
| Agent source of truth | This repository and Markdown/YAML workflow files. | Agent registry database with UI. |
| Task tracking | Simple task board or spreadsheet. | CRM/project management integration. |
| Approval queue | Markdown approval records in a dated folder. | Workflow system with signatures and audit trail. |
| Research evidence | Source tables inside research briefs. | Research database with source freshness tracking. |
| Outreach | Human-approved email drafts. | CRM/email automation with approval gates. |
| Customer discovery | Structured notes and scoring template. | Call recorder plus CRM workflow. |
| Security review | Risk checklist and security baseline. | GRC workflow and evidence repository. |
| Metrics | Weekly scorecard. | Dashboard connected to CRM, finance, and project data. |

## Definition of Done

An agent or workflow is considered active when:

- It has a named owner.
- It has clear inputs and outputs.
- It uses the shared output template.
- It has a documented approval class.
- It records required human approvals.
- It stores outputs in the workspace or approved business system.
- It has at least one success metric.
- It has been reviewed against the relevant files in `Operations/OptimizationTuning/`.
