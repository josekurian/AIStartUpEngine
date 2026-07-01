# Workspace Agent Assignment Model

Status date: June 25, 2026  
Company: Hybrid Cloud Services LLC / HybridGenAI  
Source material:

- `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`
- `Operations/WorkspaceAgents/AI_Automated_Startup_Agent_Operating_Model.md`

## 1. Purpose

This document defines how implementation work is assigned across Workspace Agents, AI Agents, Sub-Agents, and Custom GPT Assistants for the OpenAI Frontier Oracle Agent architecture.

The model keeps strategic planning, customer-facing conversations, production orchestration, and specialist execution separated. Custom GPTs and Workspace Agents can guide, collect, draft, review, and route work. Production execution must run through `AIOraclePlatformHub` and the existing HybridGenAI platform projects.

## 2. Assignment Layers

| Layer | Purpose | Owns | Does not own | Human approval gate |
| --- | --- | --- | --- | --- |
| Workspace Agents | Persistent business and implementation roles. | Plans, artifact routing, reviews, schedules, approval packets, status reporting. | Live customer execution, contract approval, pricing approval, production changes. | Founder, product owner, delivery lead, technical lead, or security/legal owner approves scoped decisions. |
| AI Agents | Domain workers with tools and workflow contracts. | Domain agent specs, demo workflows, structured outputs, tool calls through approved hub routes. | Unapproved customer data use, direct live transactions, bypassing hub guardrails. | Human approval for financial, HR, healthcare, legal, security, customer, and production actions. |
| AI Sub-Agents | Bounded specialists under a parent Workspace Agent or AI Agent. | Extraction, validation, scoring, research, evals, policy review, draft analysis. | Independent workflow ownership or external commitments. | Parent agent and assigned human reviewer approve outputs before promotion. |
| Custom GPT Assistants | Conversational front doors and copilots. | Discovery intake, guided demos, readiness questionnaires, cited summaries, action requests. | Production execution, secret storage, live credential use, external sharing without approval. | Human approves external use; technical lead approves action schemas and mode boundaries. |

## 3. Operating Rules

- Use repository documents as the first source of company truth.
- Separate facts, assumptions, recommendations, and open questions in every material output.
- Use synthetic or approved data for demos.
- Route all high-risk actions through `AIOraclePlatformHub`.
- Treat Custom GPTs as front-door experiences, not production execution engines.
- Record proposed external actions with approver, date, status, and artifact link.
- Require human approval before sending external messages, sharing security/legal artifacts, changing pricing, approving spend, signing agreements, hiring, or changing production systems.
- Use `Operations/OptimizationTuning/Optimization_Runbook.md` when proposing agent, workflow, tool, model, retrieval, eval, or approval-policy changes.
- Every implementation-ready agent must define mission, owner, inputs, outputs, tools, approval gate, audit event, eval set, fallback behavior, first tasks, and operating schedule.

## 4. Project Gates

| Gate | Required before work proceeds | Primary Workspace Agent owner | Human approver |
| --- | --- | --- | --- |
| Architecture Gate | Reference architecture approved, hub-only execution rule confirmed, demo/production split documented, OpenAPI/MCP path selected. | OpenAI Architecture Agent | Technical lead |
| Data and Security Gate | Data classification, synthetic data, approval classes, audit events, secret handling, customer-data restrictions. | Security and Governance Agent | Security/legal owner |
| Agent Design Gate | Mission, tools, inputs, outputs, constraints, sub-agent assignments, tool descriptions, fallback behavior. | Demo and Solution Architect Agent | Technical lead |
| Eval and Quality Gate | Minimum tests, structured outputs, retrieval checks, negative tests, trace/logging standards. | OpenAI Architecture Agent | Founder or technical lead |
| Commercial Gate | Buyer, pain, offer, price range, ROI hypothesis, brief, demo script, pilot/SOW assumptions. | Sales and GTM Agent | Founder |

## 5. Workspace Agent Registry

| Workspace Agent | Mission | Owner | Inputs | Outputs | Gates | First tasks | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Startup Program Manager Agent | Convert strategy into executable project plans and dependency-managed implementation work. | Founder / chief of staff | Implementation plan, operating model, roadmap, backlog, approval queue. | Master roadmap, weekly plan, blocker list, owner matrix, project-start checklist. | Founder approves priorities and project starts. | Create 2-week architecture package plan; assign first demo workstreams; publish blocker list. | Daily priority review; weekly roadmap update. |
| OpenAI Architecture Agent | Maintain OpenAI implementation standards for Custom GPTs, GPT Actions, MCP, Responses API patterns, Agents SDK patterns, evals, tracing, and tool design. | Technical lead | OpenAI architecture sources, current project boundaries, hub API inventory, eval standards. | Architecture standards, action schema requirements, trace/eval rules, tool-description checklist. | Technical lead approves architecture and tool contracts. | Draft hub-only execution policy; define OpenAPI/GPT Actions schema requirements; define trace and eval minimums. | Twice weekly during Phase 0; weekly after approval. |
| Oracle Research Agent | Keep Oracle product assumptions current and source-backed. | Product lead | Oracle AI Agent Studio, Fusion AI, OIC, OCI, Oracle AI Database, Fusion Data Intelligence references. | Research briefs, source tables, capability assumptions, risk notes. | Human approves external claims. | Build Oracle agent capability matrix; verify OIC REST/POST/JSON requirements; map Oracle-native alignment for demos. | Weekly research refresh; ad hoc before customer-facing claims. |
| Product Roadmap Agent | Convert opportunities into sequenced reusable packages. | Product owner | Market signals, demo feedback, backlog, delivery notes, sales qualification notes. | Product backlog, package roadmap, release stages, portfolio decision log. | Product owner approves roadmap changes. | Sequence first three demos; define Phase 2 service-package backlog; tag reusable accelerators. | Weekly backlog review. |
| Demo and Solution Architect Agent | Design demo and pilot flows that can be built without live customer data. | Technical lead | Agent specs, target demo outcomes, synthetic data requirements, hub boundary rules. | Demo scripts, integration maps, acceptance criteria, feasibility notes. | Technical lead approves feasibility. | Draft Finance, Healthcare Prior Authorization, and Enterprise RAG demo flows; identify synthetic data packs. | Twice weekly until three demos are scoped; weekly thereafter. |
| Security and Governance Agent | Enforce approval, privacy, data access, audit, and risk rules. | Security/legal owner | Operating model, approval classes, customer artifact drafts, data classification policy, tool registry. | Approval matrix, risk register, security baseline, audit-event requirements, customer security packet drafts. | Security/legal owner approves risk artifacts. | Create project-start gate checklist; define demo vs production data rules; define restricted-action policy. | Weekly governance review; required before external sharing. |
| Sales and GTM Agent | Convert architecture and demos into market-facing sales assets. | Sales lead | Product roadmap, demo scripts, ICP assumptions, target accounts, ROI hypotheses. | One-page briefs, outreach drafts, discovery forms, qualification criteria, approval packets. | Sales lead/founder approves every external message. | Draft Agent Factory brief; draft Finance and Healthcare assessment offers; prepare first outreach approval packet. | Twice weekly pipeline refresh; weekly asset review. |
| Delivery Operations Agent | Convert approved opportunities into implementation schedules and customer delivery plans. | Delivery lead | Discovery notes, SOW assumptions, demo acceptance criteria, risk register, implementation backlog. | Delivery plans, pilot checklist, SOW task breakdown, success metrics, handoff notes. | Founder/delivery lead approves commitments. | Create pilot delivery checklist; define acceptance criteria format; draft Fusion Migration assessment delivery plan. | Weekly delivery planning; per-opportunity handoff. |
| Knowledge Steward Agent | Keep architecture, agent, workflow, and approval artifacts organized and current. | Founder / chief of staff | Source documents, generated artifacts, workflow catalog, agent registry, approval records. | Source index, change log, stale-document report, missing artifact list, cross-links. | Human approves archive/delete decisions. | Index OpenAI Frontier project artifacts; link assignment model to implementation assignments; flag missing specs. | Monthly registry review; weekly during Phase 0. |
| Finance and ROI Agent | Estimate ROI, budget, pricing scenarios, pilot economics, and spend impact. | Founder | Pricing assumptions, delivery effort, customer pain, sales package drafts, budget notes. | ROI models, pricing recommendations, budget notes, deal economics. | Founder approves pricing and spend. | Draft ROI assumptions for first three demos; create assessment pricing scenario notes. | Monthly finance review; per-package review. |
| Legal and Compliance Intake Agent | Prepare legal and compliance review packets. | Legal reviewer / founder | NDA/MSA/SOW/DPA inputs, security responses, customer terms, data policies. | Red-flag summaries, legal checklists, review packets. | Attorney/founder approves legal terms. | Create legal review checklist for pilot/SOW artifacts; classify restricted commitments. | Per customer artifact; monthly policy review. |
| Partner Program Agent | Manage Oracle, OpenAI, NVIDIA, and cloud partner readiness activities. | Founder | Partner requirements, service package briefs, capability matrix, proof points. | Partner checklists, profile drafts, submission trackers. | Founder approves submissions. | Create Oracle/OpenAI partner readiness checklist; map first demos to partner proof points. | Monthly partner review. |
| Content and Thought Leadership Agent | Draft approved public content from source-backed company artifacts. | Founder / marketing owner | Research briefs, demos, service packages, customer-safe insights. | Content calendar, posts, article drafts, solution briefs. | Human approves publishing. | Draft source-backed content themes for Oracle AI agent factory positioning. | Weekly content planning. |

## 6. AI Agent Assignment Pattern

Every AI Agent must be assigned with this contract before build work begins:

| Field | Required content |
| --- | --- |
| Mission | Business workflow the agent owns and why it exists. |
| Parent projects | Existing platform projects used for execution, memory, security, rules, integration, or data. |
| Human owner | Role accountable for approving scope and high-risk output. |
| Inputs | Documents, data packs, tool results, user intake, source systems, and constraints. |
| Outputs | Structured artifacts, workflow state changes, drafts, recommendations, evidence, or action requests. |
| Allowed tools | Hub endpoints, MCP resources, GPT Actions, file search, web research, Oracle tools, or internal APIs. |
| Disallowed actions | Anything the agent may not do, especially live execution and external sharing. |
| Sub-agents | Narrow specialists used only when they reduce complexity or improve quality. |
| Approval gates | Human review points by risk class. |
| Eval set | Happy path, edge cases, missing data, authorization failure, prompt-injection, unsafe execution, and retrieval quality tests. |
| Audit events | Events recorded for tool use, approval, exception, external artifact, and production action. |
| Fallback behavior | Escalation path when data, authority, policy, or tool execution is unclear. |
| First tasks | Concrete first implementation tasks. |
| Schedule | Cadence for planning, execution, review, eval, and optimization. |

## 7. Custom GPT Assistant Assignment Pattern

Every Custom GPT Assistant must be assigned with this contract before publishing:

| Field | Required content |
| --- | --- |
| Purpose | Conversational job and target user. |
| Mode | Internal, demo, assessment, customer-facing, or read-only support. |
| Input intake | Questions, files, forms, or guided discovery fields it can collect. |
| Back-end path | GPT Actions, MCP, file search, or hub endpoint path. |
| Allowed outputs | Drafts, summaries, recommendations, assessment packets, demo results, or action requests. |
| Restrictions | No secrets, no live credentials, no direct transaction execution, no unapproved customer data. |
| Approval gate | Human approver for external sharing and action execution. |
| Evaluation | Refusal tests, safe-action tests, source-citation tests, mode-boundary tests. |
| First tasks | Initial instructions, action schema, test prompts, and demo script. |
| Schedule | Review cadence for instructions, actions, logs, and eval failures. |

## 8. Cadence Summary

| Cadence | Agent-led work | Human review |
| --- | --- | --- |
| Daily | Startup Program Manager Agent prepares priorities, blockers, and approval queue. | Founder approves same-day priorities. |
| Twice weekly | Sales and GTM Agent and Demo and Solution Architect Agent refresh demo/sales workstreams. | Sales lead and technical lead approve customer-facing or build-impacting changes. |
| Weekly | Product Roadmap Agent updates backlog; OpenAI Architecture Agent reviews standards; Security and Governance Agent reviews risk artifacts. | Product owner, technical lead, and security/legal owner approve changes. |
| Weekly | Evaluation and QA Sub-Agent reviews one high-friction workflow using optimization runbook standards. | Founder approves agent, workflow, model, tool, retrieval, or approval-policy changes. |
| Monthly | Finance and ROI Agent reviews economics; Knowledge Steward Agent reviews registry completeness. | Founder approves budget, activation, retirement, and archive decisions. |

## 9. Activation Sequence

1. Complete Phase 0 architecture package and assignment model.
2. Approve project-start gates.
3. Activate Workspace Agents for program management, architecture, security, demo design, product roadmap, sales, delivery, and knowledge stewardship.
4. Draft specs for the first three AI Agents: Oracle Finance Agent, Healthcare Prior Authorization Agent, and Enterprise Knowledge/RAG Agent.
5. Assign sub-agents only where they produce a bounded artifact or validation result.
6. Create Custom GPT Assistant prototypes only after mode, action path, and safety restrictions are defined.
7. Run evals and governance review before customer-facing demos.
8. Promote proven demo patterns into paid assessment and pilot packages.
