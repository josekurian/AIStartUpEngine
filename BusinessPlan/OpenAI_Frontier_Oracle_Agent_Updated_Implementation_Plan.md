# OpenAI Frontier Oracle Agent Updated Implementation Plan

Company: Hybrid Cloud Services LLC / HybridGenAI  
Plan date: June 25, 2026  
Status: Pre-project implementation plan  
Purpose: Define the implementation architecture, project boundaries, task assignment model, and project-start gates for the Oracle/OpenAI enterprise AI agent portfolio.

## 1. Executive Recommendation

HybridGenAI should proceed with a layered implementation model rather than starting many unrelated new projects.

The existing projects should remain the implementation backbone:

- `AIOraclePlatformHub`: enterprise command center, orchestration, workflow state, approval routing, audit, metrics, and customer-facing control plane.
- `AIAgentFactory`: agent templates, tool contracts, agent validation, evals, release governance, and marketplace packaging.
- `AISecurityEngine`: security, privacy, access review, data controls, human approval policy, and audit evidence.
- `AIRulesEngineO`: deterministic policy rules, approval thresholds, exception handling, and business guardrails.
- `AIMemoryEngine`: enterprise memory, retrieval, customer/workflow context, retention policy, and memory audit.
- `AIOICEngine`: Oracle Integration Cloud and Fusion execution patterns, dry-run mode, HCM/payroll workflows, and integration tools.
- `AIAIDPEngine`: Oracle data platform, RAG, SQL, document intelligence, vector search, lineage, and data governance workflows.
- `AIFusionMigrationEngine`: EBS/PeopleSoft-to-Fusion migration assessment, mapping, HDL/FBDI, cutover, testing, and Fusion administration.

Add one new umbrella project:

```text
OpenAIFrontierOracleAgentArchitecture
```

This new project should not duplicate the current engines. It should define and manage the OpenAI Frontier architecture layer:

- Custom GPT front doors and GPT Actions definitions.
- ChatGPT App / MCP integration pattern.
- OpenAPI schemas for hub and engine actions.
- Agents SDK reference patterns for production orchestration.
- Workspace Agent, AI Agent, Sub-Agent, and Assistant assignment model.
- Prompt, tool, guardrail, approval, eval, and trace standards.
- Customer/demo mode separation from production mode.

The practical build order should be:

1. Standardize the architecture and governance model.
2. Package the existing projects behind `AIOraclePlatformHub`.
3. Build the first three customer-facing demos: Finance Agent, Healthcare Prior Authorization Agent, and Enterprise Knowledge/RAG Agent.
4. Assign implementation work to Workspace Agents, AI Agents, Sub-Agents, and Assistants.
5. Promote only proven patterns into reusable accelerators and managed services.

## 2. Research Basis

This plan is based on current Oracle and OpenAI documentation reviewed before project implementation.

### Oracle Enterprise AI Findings

Oracle documentation supports an enterprise agent architecture centered on Fusion AI, integration tooling, RAG, vector search, and governed business execution.

Key findings:

- Oracle AI Agent Studio for Fusion Applications is a design-time environment for creating, configuring, validating, and deploying AI agents for enterprise workflows.
- Oracle Fusion AI readiness updates in 2026 reference agentic apps, faster playground testing, value dashboards, SharePoint connectors, and web crawler connectors.
- Oracle Integration 3 agentic AI uses integrations as tools. Oracle states that AI agents in Oracle Integration can orchestrate integrations flexibly, and integrations must be built with REST triggers, POST verbs, and JSON input/output to be agent-ready.
- Oracle Integration 3 can use RAG knowledge bases, allowing documents to become knowledge sources for agents and integrations.
- Oracle AI Database 26ai documentation emphasizes AI vector search, semantic search, Select AI, and Private Agent Factory capabilities.
- OCI Generative AI Agents documentation supports RAG patterns with Oracle AI Database and BYO vector embeddings.
- Fusion Data Intelligence provides a governed Fusion data foundation with AI-ready business semantics, prebuilt pipelines, AI models, KPIs, dashboards, and natural-language analytics.

Implication for HybridGenAI:

HybridGenAI should align with Oracle's native direction instead of building disconnected generic AI agents. The architecture should position HybridGenAI as an Oracle Enterprise AI Agent Factory partner that integrates with Fusion AI Agent Studio, Oracle Integration, Oracle AI Database, OCI, Fusion Data Intelligence, and Oracle-governed data foundations.

### OpenAI Enterprise AI Findings

OpenAI documentation supports a layered agentic architecture that separates front-door experiences from production orchestration.

Key findings:

- OpenAI's current model guidance recommends the Responses API for modern stateful, multimodal, tool-using, reasoning-model workflows.
- The Agents SDK is recommended for new agentic systems that need tool orchestration, tracing, handoffs, and state management.
- Tool design should place most tool-specific guidance in tool descriptions, including what the tool does, when to use it, required inputs, side effects, retry safety, and common error modes.
- Hosted tools, custom function tools, MCP tools, file search, web search, structured outputs, prompt caching, and tool search are core patterns for enterprise agents.
- GPT Actions allow a Custom GPT to call APIs by using an OpenAPI schema, authentication settings, and action-aware instructions.
- MCP servers can support ChatGPT Apps, deep research, and API integrations by exposing private data and tools over a standard protocol.
- In the Agents SDK, a specialist agent can be exposed as a tool when a manager should remain in control, or control can be handed off when the specialist should own the workflow.

Implication for HybridGenAI:

Custom GPTs should be used as operator-facing copilots, discovery tools, guided demos, and internal command-center interfaces. Production-grade agent execution should run behind `AIOraclePlatformHub` using Responses API / Agents SDK style orchestration, tool contracts, guardrails, human approval, tracing, and auditable state.

## 3. Architecture Decision

### Decision

Proceed with a hybrid architecture:

```text
Custom GPTs / ChatGPT Apps / Workspace Agents
        |
GPT Actions / MCP / OpenAPI Schemas
        |
AIOraclePlatformHub
        |
+----------------------+----------------------+----------------------+
|                      |                      |                      |
AIAgentFactory         AISecurityEngine       AIRulesEngineO
Agent templates        Security/governance    Deterministic rules
Tool contracts         Approval policy        Business guardrails
Evals/release gates    Audit evidence         Exception routing
        |
+----------------------+----------------------+----------------------+
|                      |                      |
AIMemoryEngine         AIOICEngine            AIAIDPEngine
RAG/memory             Oracle execution       Data/RAG/SQL/vector
        |
AIFusionMigrationEngine / Finance / Healthcare / RAG / OCI / OIC packages
```

### Why This Is the Right Split

Use current projects for reusable implementation assets. Use the new OpenAI Frontier project for architecture, interfaces, agent definitions, tool schemas, and governance standards.

This avoids three risks:

- Fragmentation: building separate agents that cannot share governance, memory, evals, or audit.
- Overbuilding: turning the 100-agent opportunity map into speculative implementation work.
- Weak production posture: relying on Custom GPT instructions for workflows that need secure tools, audit logs, approvals, and customer data controls.

## 4. Current Project vs New Project Evaluation

| Area | Current project or new project? | Evaluation |
| --- | --- | --- |
| Finance, HR, procurement, SCM agents | Current projects | Build through AIOraclePlatformHub, AIAgentFactory, AIOICEngine, AIRulesEngineO, and AISecurityEngine. |
| Healthcare prior authorization and revenue cycle | Current projects plus new package | Use current hub/security/RAG engines; create a healthcare workflow package, not a separate platform. |
| Enterprise RAG and AI memory | Current projects | Use AIMemoryEngine and AIAIDPEngine as the reusable RAG/memory foundation. |
| Fusion migration and administration | Current project | Expand AIFusionMigrationEngine into a commercial Fusion Migration AI Assessment and migration factory. |
| Oracle Database AI modernization | Current projects plus future package | Use AIAIDPEngine and AIMemoryEngine; create a database modernization package later. |
| OCI Private AI Agent Cloud | Current templates plus future package | Use EnterpriseTemplate, FrontierTemplate, EnterpriseAIAutomation, and AIOraclePlatformHub. |
| OpenAI Frontier architecture | New umbrella project | Create `OpenAIFrontierOracleAgentArchitecture` to own Custom GPTs, GPT Actions, MCP, OpenAPI schemas, Agents SDK patterns, eval standards, and task routing. |
| Custom GPTs | New artifacts inside umbrella project | Create focused GPTs for discovery, demo operation, architecture guidance, sales support, and delivery support. |
| Production agent orchestration | Current projects plus OpenAI standards | Keep orchestration behind the hub; document OpenAI Responses API and Agents SDK patterns in the umbrella project. |

## 5. OpenAI Frontier Project Scope

### Project Name

`OpenAIFrontierOracleAgentArchitecture`

### Project Mission

Define the OpenAI-facing architecture and agent operating model that connects ChatGPT, Custom GPTs, GPT Actions, MCP, OpenAPI contracts, Responses API patterns, and Agents SDK orchestration to the existing HybridGenAI Oracle AI platform.

### What It Owns

- `README.md`: architecture overview and project-start rules.
- `docs/Oracle_OpenAI_Frontier_Reference_Architecture.md`: full reference architecture.
- `docs/Custom_GPT_Strategy.md`: which Custom GPTs exist, what they can do, and what they cannot do.
- `docs/Workspace_Agent_Assignment_Model.md`: workspace agent roles, inputs, outputs, tools, and approval gates.
- `schemas/openapi/`: OpenAPI action schemas for Custom GPT / GPT Actions.
- `schemas/mcp/`: MCP tool and resource definitions for ChatGPT Apps and API integrations.
- `agents/`: AI Agent and Sub-Agent specifications.
- `assistants/`: Custom GPT / assistant instructions.
- `evals/`: test sets and expected behavior for agent workflows.
- `guardrails/`: approval, data access, safety, and production execution rules.
- `traces/`: tracing and observability standards.

### What It Must Not Own

- It must not duplicate Oracle workflow engines.
- It must not store customer secrets.
- It must not bypass `AIOraclePlatformHub`.
- It must not execute live customer transactions directly.
- It must not become the commercial product backend.

## 6. Agent Assignment Model

Implementation tasks should be assigned across four layers.

| Layer | Purpose | Examples | Execution boundary |
| --- | --- | --- | --- |
| Workspace Agents | Persistent business/project roles | Startup PM Agent, Oracle GTM Agent, Security Agent, Product Roadmap Agent | Manage plans, artifacts, routing, reviews, and approvals. |
| AI Agents | Domain workers with tools and workflows | Finance Agent, Healthcare Prior Authorization Agent, Fusion Migration Agent, Enterprise RAG Agent | Execute domain tasks through approved tools and hub workflows. |
| AI Sub-Agents | Narrow specialists under a parent agent | ROI Sub-Agent, Field Mapping Sub-Agent, Security Review Sub-Agent, Eval Sub-Agent | Perform bounded analysis, extraction, validation, testing, or drafting. |
| AI Assistants / Custom GPTs | Conversational front doors and copilots | Oracle Agent Factory GPT, Healthcare AI Assessment GPT, Fusion Migration Discovery GPT | Guide users, collect inputs, call approved actions, and surface results. |

## 7. Workspace Agent Assignments

| Workspace Agent | Mission | Owns | Human approval gate |
| --- | --- | --- | --- |
| Startup Program Manager Agent | Convert strategy into executable project plans. | master roadmap, weekly plan, dependency list, project-start checklist | founder approves priorities and project starts |
| Oracle Research Agent | Keep Oracle product assumptions current. | Oracle AI Agent Studio, Fusion AI, OIC, OCI, Oracle AI Database, Fusion Data Intelligence research briefs | human approves external claims |
| OpenAI Architecture Agent | Maintain OpenAI implementation standards. | Responses API, Agents SDK, Custom GPT, GPT Actions, MCP, eval, tracing, tool design guidance | technical lead approves architecture |
| Product Roadmap Agent | Convert opportunities into sequenced packages. | backlog, accelerator map, release stages, portfolio decision log | product owner approves roadmap |
| Demo and Solution Architect Agent | Design demo and pilot flows. | Finance, Healthcare, RAG, Fusion Migration demo scripts and acceptance criteria | technical lead approves feasibility |
| Security and Governance Agent | Enforce approval, privacy, and risk rules. | security baseline, data policy, approval matrix, audit requirements | security/legal owner approves risk artifacts |
| Sales and GTM Agent | Convert packages into sales motion. | one-page briefs, assessment offers, outreach, qualification criteria | human approves external messages |
| Delivery Operations Agent | Convert signed work into delivery plans. | SOW tasks, implementation schedule, pilot checklist, success metrics | founder/delivery lead approves commitments |
| Knowledge Steward Agent | Keep documents organized and current. | source index, version history, cross-links, stale-document review | human approves archive/delete decisions |

## 8. AI Agent Assignments

| AI Agent | Parent project | Initial implementation tasks | Sub-agents |
| --- | --- | --- | --- |
| Oracle Finance Agent | AIOraclePlatformHub, AIOICEngine, AIAgentFactory | AP/AR/close demo, policy RAG, supplier status workflow, exception routing, approval/audit flow | Finance Policy RAG Sub-Agent, AP Exception Sub-Agent, ROI Sub-Agent, Eval Sub-Agent |
| Healthcare Prior Authorization Agent | AIOraclePlatformHub, AISecurityEngine, AIMemoryEngine, AIAIDPEngine | synthetic prior auth workflow, payer policy retrieval, documentation draft, human review queue, approval tracking | Clinical Admin Sub-Agent, Payer Policy RAG Sub-Agent, HIPAA Review Sub-Agent, Evidence Sub-Agent |
| Enterprise Knowledge/RAG Agent | AIMemoryEngine, AIAIDPEngine, AISecurityEngine | document ingestion, source citation, contract/policy search, evidence package generation | Document Extraction Sub-Agent, Source Citation Sub-Agent, Contract Risk Sub-Agent, Retrieval Eval Sub-Agent |
| Fusion Migration Agent | AIFusionMigrationEngine | EBS/PeopleSoft assessment, module scoring, field mapping, HDL/FBDI expansion, cutover/test planning | Field Mapping Sub-Agent, Data Quality Sub-Agent, Cutover Planning Sub-Agent, FBDI/HDL Validation Sub-Agent |
| AI Agent Factory Agent | AIAgentFactory | top 20 agent templates, tool contracts, eval packages, release gates, marketplace metadata | Template Authoring Sub-Agent, Tool Contract Sub-Agent, Eval Design Sub-Agent |
| Governance and Approval Agent | AISecurityEngine, AIRulesEngineO | approval classes, rule packs, policy checks, audit evidence, model routing review | Approval Rules Sub-Agent, Prompt Injection Review Sub-Agent, Data Access Review Sub-Agent |
| Oracle Integration Agent | AIOICEngine | agent-ready integration patterns, REST/POST/JSON tool wrappers, monitoring, OIC execution demos | API Mapping Sub-Agent, Integration Monitoring Sub-Agent, Error Remediation Sub-Agent |
| Oracle Database AI Agent | AIAIDPEngine, AIMemoryEngine | vector search demo, SQL optimization, data quality, data catalog, governance lineage | SQL Optimization Sub-Agent, Vector Index Sub-Agent, Data Governance Sub-Agent |

## 9. Custom GPT / Assistant Strategy

Custom GPTs should be created only where a conversational operator interface creates value.

| Custom GPT / Assistant | Purpose | Back-end action path | Risk posture |
| --- | --- | --- | --- |
| Oracle Agent Factory GPT | Guide discovery, recommend agent candidates, generate readiness backlog | GPT Actions to AIOraclePlatformHub read-only endpoints | no direct live execution |
| Oracle Finance Demo GPT | Run the finance demo conversation and explain workflow outputs | GPT Actions to demo-mode Finance Agent endpoints | demo/synthetic data only |
| Healthcare AI Assessment GPT | Collect prior authorization workflow details and produce an assessment packet | GPT Actions to assessment/demo endpoints | no PHI until approved process exists |
| Enterprise RAG Analyst GPT | Query approved knowledge collections and produce cited summaries | MCP/file-search/RAG actions through hub | source-filtered and audited |
| Fusion Migration Discovery GPT | Collect legacy Oracle migration facts and prepare assessment input | GPT Actions to AIFusionMigrationEngine assessment endpoints | no live credentials |
| Security Review GPT | Help complete security questionnaires and risk reviews | read-only access to security docs and evidence packages | human approval before external sharing |

Custom GPT limitations:

- Do not use Custom GPTs as the production execution engine.
- Do not put secrets or customer credentials in GPT instructions.
- Do not allow direct transaction execution from GPT Actions.
- Do not share customer-specific outputs externally without approval.

## 10. Project-Start Gates

No implementation project should begin until these gates are satisfied.

### Gate 1: Architecture Gate

- Reference architecture approved.
- Current-vs-new project boundary approved.
- Hub-only execution rule confirmed.
- OpenAPI/MCP strategy chosen for each front-door assistant.
- Demo mode and production mode separated.

### Gate 2: Data and Security Gate

- Data classification rules defined.
- Synthetic data available for demos.
- No customer data in unapproved prompts.
- Approval classes documented.
- Audit events defined for high-risk tools.
- Secret handling and environment policy confirmed.

### Gate 3: Agent Design Gate

- Agent mission, tools, inputs, outputs, and constraints defined.
- Sub-agents assigned only where they reduce complexity.
- Tool descriptions include purpose, required inputs, side effects, retry safety, and error modes.
- Human approval gates included for financial, HR, healthcare, legal, security, and production actions.

### Gate 4: Eval and Quality Gate

- Minimum test set created.
- Structured output schemas defined where needed.
- Retrieval quality checks defined for RAG agents.
- Negative tests included for prompt injection, missing data, unclear authorization, and unsafe execution.
- Trace/logging standard defined.

### Gate 5: Commercial Gate

- Buyer, pain, offer, price range, and ROI hypothesis defined.
- One-page brief drafted.
- Demo script drafted.
- Pilot/SOW assumptions documented.
- Founder approval recorded.

## 11. Phased Implementation Roadmap

### Phase 0: Pre-Project Architecture Package - 1 to 2 weeks

Deliverables:

- Create `OpenAIFrontierOracleAgentArchitecture`.
- Create reference architecture.
- Create agent assignment model.
- Create Custom GPT strategy.
- Create OpenAPI action schema inventory.
- Create project-start checklist.
- Update AIStartUpEngine README and roadmap links.

Exit criteria:

- Founder approves the architecture and task routing model.
- No build work starts before gates are visible.

### Phase 1: First Three Demos - 3 to 8 weeks

Build:

- Oracle Finance Agent demo.
- Healthcare Prior Authorization demo.
- Enterprise Knowledge/RAG demo.

Deliverables:

- Synthetic data packs.
- Demo scripts.
- GPT front-door prototypes.
- Hub endpoints in demo mode.
- Agent specs and sub-agent specs.
- Evals and acceptance criteria.
- Security review notes.

Exit criteria:

- Each demo can be shown without live customer data.
- Each demo has a clear pilot offer and ROI story.

### Phase 2: Commercial Service Packages - 8 to 16 weeks

Package:

- Oracle AI Agent Factory Assessment.
- Fusion Autonomous Enterprise Pilot.
- Healthcare AI Automation Pilot.
- Enterprise RAG/Memory Pilot.
- Fusion Migration AI Assessment.

Deliverables:

- One-page briefs.
- Discovery forms.
- ROI calculators.
- SOW templates.
- Delivery runbooks.
- Security evidence packs.

Exit criteria:

- At least three packages can be sold as paid assessments or pilots.

### Phase 3: Production Architecture Hardening - 4 to 9 months

Build:

- Agent registry and release gates.
- Tool approval workflow.
- Trace and eval dashboard.
- Customer deployment template.
- Managed AI Operations reporting.
- Model routing and cost controls.

Exit criteria:

- A pilot can move to production without redesigning the architecture.
- Managed AI Operations has measurable support and optimization workflows.

### Phase 4: Platform and Vertical Expansion - 9 to 24 months

Expand:

- OCI Private AI Agent Cloud package.
- Oracle Database AI modernization package.
- Oracle Integration agent package.
- Manufacturing/supply chain agent pack.
- Financial services/government compliance pack.

Exit criteria:

- Expansion is driven by customer demand and reusable delivery assets.

## 12. First Implementation Backlog

### Architecture and Governance

| Priority | Task | Owner |
| --- | --- | --- |
| P0 | Create `OpenAIFrontierOracleAgentArchitecture` project skeleton | Startup Program Manager Agent |
| P0 | Draft reference architecture and hub-only execution policy | OpenAI Architecture Agent |
| P0 | Create project-start gate checklist | Security and Governance Agent |
| P0 | Define demo mode vs production mode | Demo and Solution Architect Agent |
| P1 | Define trace, eval, and structured-output standards | OpenAI Architecture Agent |
| P1 | Create Custom GPT safety rules | Security and Governance Agent |

### Agent and Tooling

| Priority | Task | Owner |
| --- | --- | --- |
| P0 | Define Finance Agent spec | Oracle Finance Agent |
| P0 | Define Healthcare Prior Authorization Agent spec | Healthcare Prior Authorization Agent |
| P0 | Define Enterprise Knowledge/RAG Agent spec | Enterprise Knowledge/RAG Agent |
| P1 | Define Fusion Migration Agent spec | Fusion Migration Agent |
| P1 | Create top 20 agent template schema | AI Agent Factory Agent |
| P1 | Define OpenAPI schema requirements for GPT Actions | OpenAI Architecture Agent |

### Sales and Delivery

| Priority | Task | Owner |
| --- | --- | --- |
| P0 | Create Agent Factory one-page brief | Sales and GTM Agent |
| P0 | Create Finance Agent demo script | Demo and Solution Architect Agent |
| P1 | Create Healthcare AI Automation one-page brief | Sales and GTM Agent |
| P1 | Create Enterprise RAG/Memory one-page brief | Sales and GTM Agent |
| P1 | Create Fusion Migration AI Assessment package | Delivery Operations Agent |

## 13. Technical Standards

### OpenAI Standards

- Use Responses API patterns for modern API-backed agent workflows.
- Use Agents SDK patterns for orchestration, handoffs, tracing, and state management where production workflows require multi-agent control.
- Use structured outputs for important business artifacts.
- Use tool descriptions as the main location for tool-specific operating rules.
- Use hosted tools where they fit, including file search and web search.
- Use custom function tools for HybridGenAI systems and Oracle workflow actions.
- Use MCP where external/private tools or ChatGPT Apps need a standard integration boundary.
- Use Custom GPTs for front-door experiences, not production execution.

### Oracle Standards

- Align Fusion agent work with Oracle AI Agent Studio concepts.
- Make Oracle Integration workflows agent-ready with REST triggers, POST verbs, and JSON input/output where applicable.
- Treat Oracle Fusion as the system of record.
- Use Fusion Data Intelligence as a governed analytics and business semantics layer where available.
- Use Oracle AI Database 26ai/vector search patterns for enterprise RAG and semantic search when appropriate.
- Use OCI/private deployment patterns for regulated workloads.

### HybridGenAI Standards

- All high-risk actions route through `AIOraclePlatformHub`.
- Every agent needs a mission, input contract, output contract, allowed tools, approval gate, audit event, eval set, and fallback behavior.
- All demo data must be synthetic or approved for use.
- All external customer artifacts require human approval.
- Local-first model routing remains preferred for eligible internal work; hosted model usage must be justified by tool need, quality, context size, or customer-facing requirements.

## 14. Success Metrics

| Timeframe | Success metric |
| --- | --- |
| 2 weeks | Architecture project created, gate checklist complete, first agent specs drafted |
| 30 days | Finance demo build underway, Custom GPT strategy approved, OpenAPI schema inventory started |
| 60 days | Finance demo usable, Healthcare and RAG demos scoped, initial eval sets created |
| 90 days | Three demos available, three service briefs ready, first paid assessment outreach active |
| 6 months | First paid assessment or pilot delivered, reusable accelerator extracted |
| 12 months | Managed AI Operations package active, agent registry and eval process operational |

## 15. Source References

Oracle sources:

- Oracle AI for Fusion Applications: AI Agent Studio documentation: https://docs.oracle.com/en/cloud/saas/fusion-ai/
- Oracle AI Agent Studio user guide: https://docs.oracle.com/en/cloud/saas/fusion-ai/aiaas/how-do-i-use-ai-agent-studio.pdf
- Oracle Fusion AI readiness updates, 26B: https://docs.oracle.com/en/cloud/saas/readiness/common/26b/common26b/26B-common-wn-t71850.htm
- Oracle Integration 3 agentic AI documentation: https://docs.oracle.com/en/cloud/paas/application-integration/aiagents/welcome-agentic-ai.html
- Steps to build an Oracle Integration AI Agent: https://docs.oracle.com/en/cloud/paas/application-integration/aiagents/steps-create-ai-agent.html
- Oracle AI Database 26ai AI/ML/analytics documentation: https://docs.oracle.com/en/database/oracle/oracle-database/26/ai.html
- Oracle AI Vector Search documentation: https://docs.oracle.com/en/database/oracle/oracle-database/26/odpnt/featAIVectorSearch.html
- OCI Generative AI Agents Oracle Database RAG guidelines: https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/oracle-db-guidelines.htm
- Oracle Fusion Data Intelligence overview: https://www.oracle.com/fusion-data-intelligence/

OpenAI sources:

- OpenAI model and reasoning guidance, Responses API, tools, Agents SDK: https://developers.openai.com/api/docs/guides/latest-model#using-reasoning-models
- OpenAI tools guide: https://developers.openai.com/api/docs/guides/tools
- OpenAI GPT Actions getting started: https://developers.openai.com/api/docs/actions/getting-started
- OpenAI MCP and ChatGPT Apps/API integration guide: https://developers.openai.com/api/docs/mcp
- OpenAI Apps SDK quickstart: https://developers.openai.com/apps-sdk/quickstart

## 16. Final Decision

Proceed with implementation preparation, but do not start building new domain projects yet.

Approved direction:

1. Keep the current projects as the implementation backbone.
2. Create `OpenAIFrontierOracleAgentArchitecture` as the new umbrella architecture project.
3. Use Custom GPTs and ChatGPT Apps as controlled front-door experiences.
4. Use `AIOraclePlatformHub` as the mandatory execution boundary.
5. Use Responses API / Agents SDK style patterns for production orchestration.
6. Assign work across Workspace Agents, AI Agents, Sub-Agents, and Assistants.
7. Start with Finance, Healthcare Prior Authorization, and Enterprise Knowledge/RAG demos.
8. Require project-start gates before implementation work begins.

This creates a controlled path from strategy to demos to paid pilots while staying aligned with Oracle's enterprise AI direction and OpenAI's current agentic architecture guidance.
