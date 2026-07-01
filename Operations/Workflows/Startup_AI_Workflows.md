# Startup AI Workflows

Status date: June 20, 2026  
Scope: Human-in-the-loop workflows for an AI-automated startup company.

Optimization requirement: Any workflow creation, tuning, expansion, or quality improvement must use `Operations/OptimizationTuning/Optimization_Runbook.md` and evaluate whether to add more AI Agents, required Sub-Agents, AI assistants, tools, retrieval paths, evals, approval gates, or workflow steps.

## Workflow 1: Daily Startup Command Center

Purpose: Turn open work, strategic priorities, and pending approvals into a daily execution plan.

Agents:

- Chief of Staff Agent
- Knowledge Steward Agent
- Finance and ROI Agent, when money decisions are involved

Inputs:

- `Operations/Startup_Execution_Checklist.md`
- `BusinessPlan/Oracle_AI_Automation_Startup_Implementation_Plan.md`
- Current task list, calendar notes, CRM updates, email inbox summaries, and pending approval records

Steps:

1. Collect open tasks, blockers, deadlines, and pending approvals.
2. Classify work by revenue impact, customer impact, risk, and urgency.
3. Propose the top 3 to 5 outcomes for the day.
4. Identify decisions only the founder can make.
5. Produce a daily plan with owners, artifacts, and approval checkpoints.

Human approval:

- Founder approves same-day priorities and any spending, pricing, customer, legal, or security decision.

Outputs:

- Daily execution plan
- Pending approval queue
- Blocker list
- End-of-day progress summary

## Workflow 2: Email Drafting and Approval

Purpose: Draft high-quality emails while keeping humans in control of all external sends.

Agents:

- Email Drafting and Approval Agent
- Sales Development Agent
- Legal and Compliance Intake Agent, when legal terms are referenced
- Security and Governance Agent, when security claims are included

Inputs:

- Recipient name, company, relationship, context, desired outcome, and tone
- Approved company positioning from `Sales/Website_Copy.md`
- Offer details from `BusinessPlan/Oracle_AI_Automation_Startup_Implementation_Plan.md`
- Relevant prior correspondence or call notes

Steps:

1. Identify email type: intro, follow-up, proposal cover note, partner note, investor update, vendor note, or internal approval.
2. Pull approved company language and offer details.
3. Draft the email with clear ask, next step, and no unsupported claims.
4. Add an approval packet with context, risks, claims used, and recommended send window.
5. Route to the human approver.
6. After approval, log final message, approver, date, and outcome.

Human approval:

- Required before every external send.
- Required for all pricing, legal, security, partnership, investor, or customer-specific commitments.

Outputs:

- Email draft
- Subject line options
- Approval record
- Follow-up reminder

## Workflow 3: Web Research

Purpose: Produce source-backed research without mixing public facts with assumptions.

Agents:

- Web Research Agent
- Knowledge Steward Agent
- Security and Governance Agent, if regulated or customer-sensitive topics are involved

Inputs:

- Research question
- Target companies, competitors, industries, or technologies
- Required output format and decision being supported

Steps:

1. Convert the request into specific research questions.
2. Search authoritative public sources first: company sites, SEC filings, official docs, analyst reports, reputable news, partner directories, and standards bodies.
3. Record source title, publisher, URL, date accessed, and confidence.
4. Extract facts, separate assumptions, and flag outdated or conflicting information.
5. Summarize implications for HybridGenAI.
6. Route externally used claims for approval.

Human approval:

- Required before using research claims in website copy, sales decks, proposals, partner submissions, investor updates, or customer-facing documents.

Outputs:

- Research brief
- Source table
- Confidence rating
- External-use approval checklist

## Workflow 4: Market Research and Positioning

Purpose: Keep the company focused on the best Oracle AI automation markets and buyer segments.

Agents:

- Market Research Agent
- Sales Development Agent
- Finance and ROI Agent
- Product Roadmap Agent

Inputs:

- Business plan and GTM materials
- Web research briefs
- Discovery call notes
- Competitor findings
- Pipeline outcomes

Steps:

1. Review current ICP: Oracle Fusion ERP/HCM/SCM/EPM customers with manual back-office work.
2. Compare segments by pain severity, budget, access, sales cycle, urgency, and proof-point fit.
3. Update buyer personas and top pain narratives.
4. Identify competitor positioning and differentiation.
5. Recommend changes to messaging, offers, pricing, or target list.
6. Route strategic changes to founder for approval.

Human approval:

- Required before changing ICP, offers, pricing, website messaging, or public positioning.

Outputs:

- ICP brief
- Competitor matrix
- Market assumptions log
- Messaging recommendations

## Workflow 5: Target Account Research and Outreach

Purpose: Build a qualified list of Oracle customer accounts and prepare personalized outreach.

Agents:

- Sales Development Agent
- Web Research Agent
- Email Drafting and Approval Agent
- Market Research Agent

Inputs:

- Target industries from the business plan
- Buyer titles: CIO, CFO, CHRO, VP Shared Services, VP Finance Transformation, Oracle program leader
- Account qualification criteria and exclusion rules

Steps:

1. Build account candidates by industry, Oracle fit, automation pain, and buyer accessibility.
2. Research each account for relevant triggers: Oracle transformation, finance shared services, hiring, acquisitions, cost initiatives, compliance needs, or AI announcements.
3. Score accounts using fit, urgency, value, access, and risk.
4. Draft personalized outreach with one clear reason to talk.
5. Route outreach for human approval.
6. Track status, next follow-up, and response outcome.

Human approval:

- Required before sending outreach or importing contact data into a third-party system.

Outputs:

- Target-account list
- Account research brief
- Outreach draft
- Follow-up sequence

## Workflow 6: Customer Discovery and Assessment

Purpose: Turn sales conversations into structured assessment opportunities.

Agents:

- Customer Discovery Agent
- Market Research Agent
- Proposal and SOW Agent
- Security and Governance Agent

Inputs:

- `Sales/Oracle_AI_Automation_Assessment.md`
- Buyer context, account research, prior notes, and known pain points

Steps:

1. Prepare call agenda and discovery questions.
2. Map buyer pain to finance, HR, procurement, reporting, document AI, or Oracle integration workflows.
3. Capture current-state process, systems, volume, exceptions, manual effort, security constraints, and success metrics.
4. Score opportunity fit and recommend next step.
5. Draft follow-up email and assessment proposal outline.

Human approval:

- Required before sending recap, pricing, assessment scope, or implementation timeline.

Outputs:

- Discovery agenda
- Call summary
- Opportunity score
- Assessment recommendation
- Follow-up draft

## Workflow 7: Proposal, SOW, and Approval Package

Purpose: Create customer-ready commercial drafts while preserving legal and founder review.

Agents:

- Proposal and SOW Agent
- Finance and ROI Agent
- Legal and Compliance Intake Agent
- Security and Governance Agent
- Demo and Solution Architect Agent

Inputs:

- Discovery notes
- ROI estimate
- Offer definitions from the business plan
- Legal templates from `Docs/HybridGenAI_Startup_Document_Package/`
- Security baseline from `Security/AI_Security_And_Governance_Baseline.md`

Steps:

1. Confirm scope, assumptions, dependencies, timeline, pricing range, and acceptance criteria.
2. Draft proposal or SOW using approved offer language.
3. Add technical approach, governance approach, security assumptions, and customer responsibilities.
4. Produce legal/security review checklist.
5. Route for founder, legal, and technical review.
6. Log approval or revision requests.

Human approval:

- Required before sharing any proposal, SOW, price, legal term, or delivery commitment.

Outputs:

- Proposal draft
- SOW draft
- ROI summary
- Approval packet
- Risk and assumption register

## Workflow 8: Demo and Solution Architecture

Purpose: Keep demos aligned with sales promises and technical delivery reality.

Agents:

- Demo and Solution Architect Agent
- Product Roadmap Agent
- Security and Governance Agent

Inputs:

- `Architecture/Oracle_Finance_Agent_Demo_Spec.md`
- `Architecture/Oracle_AI_Agent_Reference_Architecture.md`
- Customer discovery notes

Steps:

1. Identify demo objective and buyer audience.
2. Select demo storyline: finance, HR, procurement, reporting, or document AI.
3. Confirm data sensitivity and use mock data unless customer-approved data handling exists.
4. Define script, success criteria, screenshots, test data, and fallback path.
5. Run readiness checklist before customer demo.
6. Capture post-demo questions and convert reusable needs into product backlog.

Human approval:

- Required before showing customer-specific architecture or using customer data.

Outputs:

- Demo script
- Architecture outline
- Readiness checklist
- Post-demo notes
- Product backlog inputs

## Workflow 9: Security, Legal, and Governance Review

Purpose: Make sure AI automation work stays enterprise-safe.

Agents:

- Security and Governance Agent
- Legal and Compliance Intake Agent
- Knowledge Steward Agent

Inputs:

- `Security/AI_Security_And_Governance_Baseline.md`
- Legal templates
- Customer security questionnaire
- Proposed architecture, data flow, and workflow details

Steps:

1. Identify data types, systems, users, roles, and external tools.
2. Classify risks: privacy, security, compliance, model behavior, tool execution, data retention, access, and audit.
3. Draft response with facts only and mark unknowns.
4. Recommend controls, approvals, and open legal questions.
5. Route to human reviewer.

Human approval:

- Required before any legal, compliance, security, or privacy response is sent externally.

Outputs:

- Security questionnaire draft
- Risk register update
- Control checklist
- Legal review packet

## Workflow 10: Partner Program Readiness

Purpose: Manage Oracle, OpenAI, NVIDIA, and cloud partner application readiness.

Agents:

- Partner Program Agent
- Content and Thought Leadership Agent
- Security and Governance Agent
- Demo and Solution Architect Agent

Inputs:

- `PartnerProgram/Oracle_Partner_Readiness.md`
- Solution briefs, website copy, demo scope, security baseline, company profile

Steps:

1. Identify partner program requirements and submission fields.
2. Draft profile language, solution summaries, target industries, and technical differentiators.
3. Gather required collateral and evidence.
4. Route submission package for founder approval.
5. Track submitted, pending, blocked, and approved statuses.

Human approval:

- Required before any partner profile, claim, or application is submitted.

Outputs:

- Partner readiness checklist
- Partner profile draft
- Submission packet
- Status tracker

## Workflow 11: Content and Thought Leadership

Purpose: Create consistent public content that supports Oracle AI automation credibility.

Agents:

- Content and Thought Leadership Agent
- Market Research Agent
- Security and Governance Agent

Inputs:

- Approved positioning
- Market research briefs
- Customer-safe lessons learned
- Product and demo updates

Steps:

1. Build monthly content calendar.
2. Draft LinkedIn posts, blog outlines, solution notes, and newsletter updates.
3. Check claims against approved sources and company positioning.
4. Remove confidential or customer-identifying details unless explicitly approved.
5. Route to founder for publishing approval.

Human approval:

- Required before publishing.

Outputs:

- Content calendar
- Draft posts
- Claim/source checklist
- Publishing approval record

## Workflow 12: Product Roadmap and Backlog

Purpose: Turn repeated market and delivery signals into a disciplined platform roadmap.

Agents:

- Product Roadmap Agent
- Demo and Solution Architect Agent
- Customer Discovery Agent
- Finance and ROI Agent

Inputs:

- `ProductRoadmap/HybridGenAI_Platform_Roadmap.md`
- Sales notes, demo questions, delivery blockers, support requests, and technical constraints

Steps:

1. Collect product signals from research, discovery, proposals, demos, and delivery.
2. Cluster needs by use case, buyer value, reuse potential, implementation effort, and risk.
3. Convert qualified needs into roadmap candidates.
4. Recommend next features, deferrals, or rejected items.
5. Route roadmap changes for approval.

Human approval:

- Required before roadmap commitments are shared externally or engineering work is prioritized.

Outputs:

- Backlog update
- Roadmap recommendation
- Release note draft
- Decision log

## Workflow 13: Agent, Workflow, And Assistant Optimization

Purpose: Continuously improve AI Agents, AI Workflows, required Sub-Agents, AI assistants, prompts, tools, retrieval, evals, cost, performance, reliability, and governance.

Agents:

- Chief of Staff Agent
- Knowledge Steward Agent
- Product Roadmap Agent
- Security and Governance Agent
- Evaluation and QA Sub-Agent
- Tool Safety Sub-Agent, when tools, MCP servers, connectors, or assistants are involved
- Claims Review Sub-Agent, when public, sales, partner, or proposal claims are involved

Inputs:

- `Operations/OptimizationTuning/README.md`
- `Operations/OptimizationTuning/Optimization_Runbook.md`
- Active workflow outputs, failure logs, approval queue, customer feedback, cost notes, and manual-rework patterns

Steps:

1. Identify the agent, workflow, assistant, prompt, retrieval path, model route, or tool being tuned.
2. Review the relevant optimization file under `Operations/OptimizationTuning/`.
3. Decide whether to add, split, upgrade, or retire AI Agents, required Sub-Agents, or AI assistants.
4. Update workflow steps, context, tools, outputs, approval gates, and evaluation criteria.
5. Run the required quality, security, governance, cost, performance, and reliability checks.
6. Route agent, workflow, model, tool, approval-policy, or customer-facing changes for human approval.
7. Record the tuning decision, owner, activation date, and next review date.

Human approval:

- Required before activating new production agents, write-capable tools, model/provider changes, approval-policy changes, customer-facing output changes, or external actions.

Outputs:

- Optimization tuning packet
- Updated agent or workflow definition
- Required sub-agent or assistant recommendation
- Evaluation scorecard
- Approval record, when needed
