# Agent Implementation Task Assignments

Status date: June 25, 2026  
Company: Hybrid Cloud Services LLC / HybridGenAI  
Source material:

- `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`
- `Operations/WorkspaceAgents/AI_Automated_Startup_Agent_Operating_Model.md`

## 1. Implementation Rule

Do not begin live customer execution from these assignments. These tasks prepare the OpenAI Frontier Oracle Agent architecture, demo workflows, action schemas, evals, and approval-controlled front doors. Production or customer-system execution must route through `AIOraclePlatformHub` and the existing platform projects.

## 2. Phase 0: Architecture Package Assignments

| Priority | Assignment | Owner | Inputs | Outputs | Gate | First task | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P0 | Create agent assignment operating package. | Startup Program Manager Agent | Implementation plan, startup operating model, OpenAI Frontier project structure. | Workspace assignment model, implementation assignment file, owner matrix. | Founder approves task routing model. | Publish this assignment file and route owners for review. | Complete in week 1; update weekly. |
| P0 | Define hub-only execution and demo/production split. | OpenAI Architecture Agent | Current project boundaries, `AIOraclePlatformHub` role, Custom GPT strategy, OpenAI tool patterns. | Hub-only execution policy, demo-mode rules, production-mode restrictions. | Technical lead approves architecture. | Draft policy section for reference architecture and guardrails. | Week 1; review twice weekly until approved. |
| P0 | Create project-start gate checklist. | Security and Governance Agent | Approval classes, restricted actions, data handling rules, security baseline. | Gate checklist covering architecture, data/security, agent design, eval/quality, commercial readiness. | Security/legal owner approves risk model. | Convert gates into reusable review template. | Week 1; required before any demo build. |
| P0 | Scope first three demos. | Demo and Solution Architect Agent | Finance, Healthcare Prior Authorization, Enterprise RAG opportunities, synthetic-data rule, hub boundary. | Demo scripts, acceptance criteria, integration maps, synthetic data requirements. | Technical lead approves feasibility. | Create draft demo flows and identify missing source data. | Weeks 1-2; twice weekly review. |
| P1 | Define trace, eval, and structured-output standards. | OpenAI Architecture Agent | Evals requirement, trace/logging standard, structured output needs, negative test list. | Eval checklist, trace event catalog, structured-output schema requirements. | Founder or technical lead approves quality bar. | Define minimum eval cases for each first-demo agent. | Week 2; weekly after adoption. |
| P1 | Create Custom GPT safety rules. | Security and Governance Agent | GPT front-door limits, approval classes, data restrictions, external sharing rules. | Assistant safety baseline, mode-boundary tests, refusal rules. | Security/legal owner approves. | Draft restrictions for demo, assessment, read-only, and customer-facing assistants. | Week 2; review before publishing assistants. |

## 3. Workspace Agent Implementation Assignments

| Workspace Agent | Human owner | Inputs | Outputs | Gates | First implementation tasks | Schedule |
| --- | --- | --- | --- | --- | --- | --- |
| Startup Program Manager Agent | Founder / chief of staff | Roadmap, backlog, approval queue, architecture files, delivery dependencies. | Weekly execution plan, owner matrix, blocker list, project-start checklist, status report. | Founder approval for priorities and new project starts. | Build 2-week Phase 0 plan; assign task owners; create weekly status template. | Daily status; weekly planning. |
| OpenAI Architecture Agent | Technical lead | OpenAI standards, current project boundaries, hub API inventory, tool/action requirements. | Architecture decisions, GPT Actions requirements, MCP pattern, tool-description checklist, trace/eval baseline. | Technical lead approval for architecture and tool contracts. | Draft hub-only policy; define action schema requirements; create eval and tracing acceptance criteria. | Twice weekly in Phase 0; weekly after. |
| Oracle Research Agent | Product lead | Oracle AI Agent Studio, Fusion AI, OIC, OCI, AI Database, Fusion Data Intelligence sources. | Source-backed briefs, Oracle capability matrix, claims register. | Human approval before external claims. | Produce Oracle capability matrix mapped to first three demos. | Weekly; ad hoc before external artifacts. |
| Product Roadmap Agent | Product owner | Demo scope, sales signals, delivery notes, market assumptions, implementation backlog. | Prioritized backlog, release sequence, accelerator map, portfolio decision log. | Product owner approval for roadmap changes. | Sequence Phase 1 demos and Phase 2 packages; tag dependencies by platform project. | Weekly backlog review. |
| Demo and Solution Architect Agent | Technical lead | Agent specs, customer workflows, synthetic data packs, acceptance criteria, platform boundaries. | Demo scripts, pilot flow diagrams, integration maps, feasibility notes, acceptance tests. | Technical lead approval for feasibility. | Draft Finance, Healthcare, and RAG demo scripts; list hub endpoints needed. | Twice weekly through demo scoping; weekly thereafter. |
| Security and Governance Agent | Security/legal owner | Approval classes, data rules, customer artifact drafts, tool registry, audit requirements. | Approval matrix, risk register, audit-event requirements, customer security packet drafts. | Security/legal approval for risk artifacts and external sharing. | Create restricted-action list; define synthetic-data requirement; draft approval matrix. | Weekly; mandatory before external sharing. |
| Sales and GTM Agent | Sales lead / founder | ICP notes, service packages, ROI hypotheses, demo scripts, target accounts. | One-page briefs, outreach drafts, discovery forms, qualification criteria, approval packets. | Sales lead or founder approves every external message. | Draft Agent Factory one-page brief; draft Finance and Healthcare assessment offers. | Twice weekly pipeline and asset refresh. |
| Delivery Operations Agent | Delivery lead | Discovery notes, SOW assumptions, demo acceptance criteria, risk register, package roadmap. | Pilot checklist, delivery schedule, SOW task breakdown, implementation handoff, success metrics. | Founder/delivery lead approval for customer commitments. | Create delivery checklist for paid assessment; draft Fusion Migration assessment workplan. | Weekly; per opportunity. |
| Knowledge Steward Agent | Founder / chief of staff | OpenAI Frontier artifacts, workflow catalog, registry, approval records, generated outputs. | Source index, stale-document report, cross-links, missing artifact list, change log. | Human approval for archive/delete decisions. | Index new assignment files; identify missing agent specs, schemas, evals, and guardrails. | Weekly in Phase 0; monthly after. |

## 4. AI Agent Implementation Assignments

| AI Agent | Parent projects | Human owner | Inputs | Outputs | Gates | First implementation tasks | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Oracle Finance Agent | `AIOraclePlatformHub`, `AIOICEngine`, `AIAgentFactory`, `AIRulesEngineO`, `AISecurityEngine` | Technical lead / founder | Synthetic AP/AR/close data, finance policies, supplier status examples, approval rules, demo script. | Finance demo workflow, exception summaries, policy-grounded answers, approval requests, audit events, ROI notes. | Finance actions, pricing, customer-specific outputs, and production transactions require human approval. | Draft agent spec; define AP exception workflow; define policy RAG input contract; identify hub endpoints; create eval set. | Phase 1 build track; twice weekly demo review; weekly eval review. |
| Healthcare Prior Authorization Agent | `AIOraclePlatformHub`, `AISecurityEngine`, `AIMemoryEngine`, `AIAIDPEngine` | Security/legal owner / technical lead | Synthetic patient/admin data, payer policy examples, documentation requirements, approval queue rules. | Prior-auth assessment packet, payer policy summary, missing evidence list, human review queue item, audit trail. | No PHI until approved process exists; clinical, legal, payer, or customer-facing outputs require review. | Draft synthetic workflow; define payer policy retrieval contract; create HIPAA-style safety checks; build documentation draft schema. | Phase 1 scope; weekly security review; twice weekly during demo build. |
| Enterprise Knowledge/RAG Agent | `AIMemoryEngine`, `AIAIDPEngine`, `AISecurityEngine`, `AIOraclePlatformHub` | Product owner / security owner | Approved documents, source metadata, access rules, retrieval policy, citation requirements. | Cited summaries, evidence packages, contract/policy search results, retrieval quality reports. | External summaries and customer-specific outputs require approval; source access must be enforced. | Define document ingestion contract; create citation output schema; define retrieval eval set; identify access-control requirements. | Phase 1 scope; weekly retrieval eval. |
| Fusion Migration Agent | `AIFusionMigrationEngine`, `AIOraclePlatformHub`, `AIAgentFactory`, `AISecurityEngine` | Delivery lead | Legacy EBS/PeopleSoft assessment inputs, module inventory, field mappings, HDL/FBDI patterns, cutover assumptions. | Migration assessment, module score, field mapping draft, cutover/test plan, delivery risk list. | Customer-specific migration recommendations and SOW commitments require founder/delivery approval. | Draft assessment intake form; define field-mapping output schema; create migration scoring rubric. | Phase 2 package prep; weekly until package ready. |
| AI Agent Factory Agent | `AIAgentFactory`, `AIOraclePlatformHub`, `AISecurityEngine` | Product owner | Assignment model, tool contract standards, eval requirements, release gates, marketplace package needs. | Agent template schema, top 20 agent templates, tool contracts, eval packages, release-gate checklist. | Product owner and technical lead approve templates before reuse. | Draft top 20 template inventory; define standard agent spec format; create release-gate checklist. | Weekly; higher cadence during accelerator extraction. |
| Governance and Approval Agent | `AISecurityEngine`, `AIRulesEngineO`, `AIOraclePlatformHub` | Security/legal owner | Approval classes, business rules, restricted actions, audit requirements, prompt-injection tests. | Approval rules, policy checks, risk notes, audit evidence, model/tool review recommendations. | Security/legal approval required for risk policy changes. | Define approval rule pack; create prompt-injection review checklist; map actions to approval classes. | Weekly governance review; required before production promotion. |
| Oracle Integration Agent | `AIOICEngine`, `AIOraclePlatformHub`, `AIAgentFactory` | Technical lead | Integration inventory, OIC REST/POST/JSON requirements, API mapping, monitoring needs. | Agent-ready integration patterns, tool wrappers, error remediation notes, monitoring events. | Technical lead approval for integration tools; production execution requires explicit authorization. | Define agent-ready integration pattern; draft API mapping template; identify first demo integrations. | Weekly; twice weekly during active integration build. |
| Oracle Database AI Agent | `AIAIDPEngine`, `AIMemoryEngine`, `AIOraclePlatformHub`, `AISecurityEngine` | Technical lead / data owner | Vector search requirements, SQL examples, data catalog, governance lineage, synthetic data. | Vector search demo, SQL optimization notes, data quality report, lineage and governance summary. | Data owner approval for governed data use and customer-facing results. | Define vector index requirements; draft SQL optimization task template; create data governance output schema. | Phase 2/3 prep; monthly until active build. |

## 5. Sub-Agent Implementation Assignments

| Sub-Agent | Parent agent | Owner | Inputs | Outputs | Gate | First tasks | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Finance Policy RAG Sub-Agent | Oracle Finance Agent | Oracle Finance Agent owner | Finance policies, policy metadata, user question, citation rules. | Cited policy answer, confidence note, missing-source warning. | Parent agent reviews before demo/customer use. | Define retrieval corpus and citation format; create negative tests for unsupported answers. | Weekly retrieval eval during Finance demo build. |
| AP Exception Sub-Agent | Oracle Finance Agent | Oracle Finance Agent owner | AP transaction example, supplier status, tolerance rules, approval thresholds. | Exception classification, recommended next step, approval requirement. | Finance/restricted actions require human approval. | Create exception taxonomy and structured output schema. | Twice weekly during Finance demo build. |
| ROI Sub-Agent | Oracle Finance Agent / Finance and ROI Agent | Founder | Time-saved assumptions, cost baseline, pilot pricing, implementation effort. | ROI estimate, assumptions table, sensitivity notes. | Founder approves pricing and ROI claims. | Draft ROI model for first three demos. | Monthly; per package. |
| Clinical Admin Sub-Agent | Healthcare Prior Authorization Agent | Security/legal owner | Synthetic care admin scenario, prior-auth requirements, documentation checklist. | Admin workflow summary, missing documentation list. | Healthcare output requires human review. | Create synthetic scenario checklist and output schema. | Weekly during Healthcare demo scope. |
| Payer Policy RAG Sub-Agent | Healthcare Prior Authorization Agent | Healthcare agent owner | Payer policy examples, source metadata, request details. | Cited payer policy summary, evidence requirements, uncertainty flags. | Parent agent and security review before external use. | Define payer policy retrieval tests. | Weekly retrieval eval. |
| HIPAA Review Sub-Agent | Healthcare Prior Authorization Agent / Governance and Approval Agent | Security/legal owner | Healthcare outputs, data fields, sharing context, approval class. | Privacy risk note, data minimization recommendation, approval requirement. | Security/legal approval required. | Create PHI-risk checklist for synthetic and future approved data. | Required for every healthcare demo review. |
| Evidence Sub-Agent | Healthcare Prior Authorization Agent / Enterprise Knowledge/RAG Agent | Product owner | Source documents, citations, request criteria, generated packet. | Evidence table, source gaps, traceable support list. | Parent agent approves before packet promotion. | Define evidence table schema. | Weekly during demo build. |
| Document Extraction Sub-Agent | Enterprise Knowledge/RAG Agent | Product owner | Approved documents, extraction schema, source metadata. | Extracted fields, source references, uncertainty flags. | Parent agent reviews extraction quality. | Define extraction schema and sample test docs. | Weekly until ingestion stable. |
| Source Citation Sub-Agent | Enterprise Knowledge/RAG Agent | Product owner | Retrieved passages, source metadata, generated response. | Citation validation report, unsupported-claim list. | Parent agent blocks unsupported external output. | Create citation validation checklist. | Weekly retrieval eval; per external artifact. |
| Contract Risk Sub-Agent | Enterprise Knowledge/RAG Agent / Legal and Compliance Intake Agent | Legal reviewer / founder | Contract or policy excerpts, risk taxonomy, sharing context. | Red-flag summary, risk classification, review packet. | Attorney/founder approves legal interpretation and terms. | Draft risk taxonomy and escalation rules. | Per contract artifact. |
| Retrieval Eval Sub-Agent | Enterprise Knowledge/RAG Agent / OpenAI Architecture Agent | Technical lead | Test questions, expected sources, generated answers, retrieval logs. | Retrieval score, failure cases, tuning recommendations. | Technical lead approves retrieval changes. | Create first 20 test questions for Enterprise RAG. | Weekly. |
| Field Mapping Sub-Agent | Fusion Migration Agent | Delivery lead | Legacy field list, Fusion target fields, mapping rules. | Field mapping draft, confidence score, exception list. | Delivery lead approves customer-facing mapping. | Define mapping schema and exception categories. | Weekly during Fusion package prep. |
| Data Quality Sub-Agent | Fusion Migration Agent / Oracle Database AI Agent | Data owner | Source data profile, quality rules, migration requirements. | Data quality findings, remediation backlog, risk score. | Data owner approves use of governed data. | Create quality scoring rubric. | Weekly during migration assessment. |
| Cutover Planning Sub-Agent | Fusion Migration Agent | Delivery lead | Migration scope, dependencies, testing requirements, resource assumptions. | Cutover checklist, test plan draft, risk list. | Delivery lead/founder approves commitments. | Draft cutover checklist template. | Per migration assessment. |
| FBDI/HDL Validation Sub-Agent | Fusion Migration Agent | Delivery lead | FBDI/HDL files or schema examples, validation rules, load assumptions. | Validation findings, correction list, unresolved questions. | Delivery lead approves customer-facing guidance. | Define validation rules inventory. | Per migration assessment. |
| Template Authoring Sub-Agent | AI Agent Factory Agent | Product owner | Assignment pattern, domain agent examples, reusable fields. | Agent template drafts and metadata. | Product owner approves template reuse. | Draft standard agent specification template. | Weekly. |
| Tool Contract Sub-Agent | AI Agent Factory Agent / OpenAI Architecture Agent | Technical lead | Hub endpoint inventory, tool descriptions, side effects, retry rules. | Tool contract draft, action schema checklist, error-mode notes. | Technical lead approves contracts. | Create tool-description checklist and sample tool contract. | Weekly; per new tool. |
| Eval Design Sub-Agent | AI Agent Factory Agent / OpenAI Architecture Agent | Technical lead | Agent specs, risk classes, output schemas, failure modes. | Eval cases, expected outputs, negative tests. | Technical lead approves eval package. | Create eval template for Finance, Healthcare, and RAG agents. | Weekly. |
| Approval Rules Sub-Agent | Governance and Approval Agent | Security/legal owner | Approval classes, action list, business guardrails. | Rule pack draft, approval routing matrix. | Security/legal owner approves. | Map first-demo actions to approval classes. | Weekly. |
| Prompt Injection Review Sub-Agent | Governance and Approval Agent | Security/legal owner | Prompts, tool descriptions, RAG corpus, assistant instructions. | Attack scenarios, mitigation notes, failed test cases. | Security/legal and technical lead approve. | Create negative tests for RAG and tool-use workflows. | Weekly during build; before release. |
| Data Access Review Sub-Agent | Governance and Approval Agent | Security/legal owner / data owner | Data sources, roles, permissions, workflow context. | Access review report, data minimization notes, blocked access list. | Data owner approves access. | Define access-control checklist. | Required before data-source activation. |

## 6. Custom GPT Assistant Implementation Assignments

| Assistant | Owner | Inputs | Outputs | Back-end path | Gates | First tasks | Schedule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Oracle Agent Factory GPT | Product owner | Discovery answers, buyer role, current Oracle footprint, process pain, readiness constraints. | Agent candidate list, readiness backlog, assessment packet, recommended next steps. | Read-only GPT Actions to `AIOraclePlatformHub` assessment endpoints. | Founder approves external assessment packet; technical lead approves action schema. | Draft assistant instructions; define discovery intake fields; create read-only OpenAPI schema stub; write mode-boundary tests. | Review weekly during Phase 1; monthly after. |
| Oracle Finance Demo GPT | Technical lead | Synthetic finance scenario, demo script, policy/RAG outputs, exception results. | Guided demo conversation, finance workflow explanation, approval-request preview, ROI assumptions. | Demo-mode GPT Actions to Finance Agent endpoints through hub. | Demo only; no live finance transactions; technical lead approves demo behavior. | Draft demo script prompts; define synthetic data guardrail; create no-live-execution tests. | Twice weekly during Finance demo build. |
| Healthcare AI Assessment GPT | Security/legal owner | Synthetic or approved intake data, workflow pain, payer policy examples, operational constraints. | Prior-auth assessment draft, evidence needs, process improvement notes, human review packet. | Assessment/demo GPT Actions through hub; no PHI until approved. | Security/legal approves data handling and external packet. | Draft intake questionnaire; define PHI refusal and escalation rules; create assessment output schema. | Weekly; required security review before use. |
| Enterprise RAG Analyst GPT | Product owner / security owner | Approved knowledge collections, source filters, user query, citation requirements. | Cited summary, evidence package, source gap list. | MCP/file-search/RAG actions through hub and approved collections. | Source-filter and access-control review required; external sharing approved by human. | Draft assistant instructions; define citation requirement; create unsupported-claim refusal tests. | Weekly retrieval/eval review. |
| Fusion Migration Discovery GPT | Delivery lead | Legacy Oracle footprint, module inventory, pain points, migration timeline, constraints. | Migration assessment intake, readiness score draft, missing-data list. | Read-only GPT Actions to AIFusionMigrationEngine assessment endpoints through hub. | Founder/delivery lead approves customer-facing assessment and SOW implications. | Draft discovery form; define migration scoring inputs; create no-credential rule tests. | Weekly during package prep. |
| Security Review GPT | Security/legal owner | Security policy docs, approval matrix, audit evidence, customer questionnaire draft. | Security questionnaire draft, evidence packet, red-flag list. | Read-only access to approved security docs and evidence packages. | Security/legal owner approves every external response. | Draft instructions for evidence-only answers; create external-sharing approval reminder; define unsupported-answer behavior. | Weekly governance review; per questionnaire. |

## 7. First 30-Day Workplan

| Week | Primary outcomes | Owners |
| --- | --- | --- |
| Week 1 | Assignment model published, project-start gates drafted, hub-only execution policy drafted, first-demo scope started. | Startup Program Manager Agent, OpenAI Architecture Agent, Security and Governance Agent, Demo and Solution Architect Agent |
| Week 2 | Gate checklist approved, Custom GPT safety rules drafted, Finance/Healthcare/RAG agent specs drafted, synthetic-data needs identified. | Security and Governance Agent, OpenAI Architecture Agent, AI Agent owners |
| Week 3 | Finance demo workflow contract, Enterprise RAG ingestion/citation contract, Healthcare prior-auth packet schema, first eval cases. | Oracle Finance Agent, Enterprise Knowledge/RAG Agent, Healthcare Prior Authorization Agent, Eval Design Sub-Agent |
| Week 4 | One-page service briefs, demo acceptance criteria, initial action schema inventory, delivery checklist, approval queue ready. | Sales and GTM Agent, Demo and Solution Architect Agent, Delivery Operations Agent, Knowledge Steward Agent |

## 8. Required Output Standards

Every assigned work product must include:

- Owner and accountable human approver.
- Source inputs used.
- Output artifact path or planned path.
- Risk class: low, medium, high, or restricted.
- Approval status.
- Open questions and assumptions.
- Next action and due cadence.
- Related gate or eval requirement.

## 9. Release and Promotion Gates

| Promotion step | Required evidence |
| --- | --- |
| Assignment to active build | Owner, inputs, outputs, tools, gates, first tasks, schedule, and fallback behavior documented. |
| Demo-ready | Synthetic data confirmed, hub path defined, demo script complete, eval set passing, security review complete. |
| Customer-facing assessment | One-page brief, discovery intake, approval record, security review, ROI assumptions, human-approved messaging. |
| Paid pilot | SOW assumptions, delivery plan, success metrics, data handling plan, approval matrix, support plan. |
| Production-ready | Production architecture review, access controls, audit events, eval dashboard, rollback/fallback plan, customer approvals. |

## 10. Standing Optimization Assignment

The Evaluation and QA Sub-Agent must review one high-friction workflow each week using `Operations/OptimizationTuning/Optimization_Runbook.md`.

Required review outputs:

- Workflow reviewed.
- Failure or friction observed.
- Proposed change to agent, sub-agent, assistant, prompt, tool, model route, retrieval setup, eval, cost control, or approval policy.
- Risk class and approval requirement.
- Owner for implementation.
- Next review date.

Founder approval is required before activating changes that affect external artifacts, customer workflows, production execution, pricing, legal/security posture, or spend.
