# First Three Demo Implementation Backlog

Company: Hybrid Cloud Services LLC / HybridGenAI  
Date: June 25, 2026  
Status: Demo implementation backlog  
Scope: Oracle Finance Agent, Healthcare Prior Authorization Agent, and Enterprise Knowledge/RAG Agent

## 1. Backlog Principles

These demos prove the OpenAI Frontier Oracle Agent architecture without creating separate product backends. All demo workflows must use synthetic or approved demo data, route through `AIOraclePlatformHub`, and preserve Oracle as the system of record.

Required implementation posture:

- Custom GPTs, ChatGPT Apps, and Workspace Agents act as controlled front doors.
- Production-style execution remains behind `AIOraclePlatformHub`.
- Domain engines are reached only through hub adapters.
- Write-like, financial, clinical, legal, security, or production actions become drafts or approval requests.
- Every demo must generate audit evidence for prompt, retrieval, tool intent, policy decision, approval state, and final output.
- Demo mode and production mode must be visibly separated in configuration, UI labels, traces, and data stores.
- Local-first model routing is preferred for backend preparation when quality and tool needs allow it.

## 2. Shared P0 Backlog

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P0 | Confirm demo-mode execution boundary | OpenAI Architecture Agent | Hub-only route map | Every external request enters through `AIOraclePlatformHub`; no demo endpoint calls internal engines directly. |
| P0 | Create synthetic data policy | Security and Governance Agent | Demo data handling note | No live customer credentials, PHI, payroll data, or unapproved customer documents are required. |
| P0 | Define shared audit event schema | OpenAI Architecture Agent | Audit event contract | Audit records include user/session, timestamp, data source IDs, retrieved chunks, tool intent, approval decision, and final answer reference. |
| P0 | Define shared approval classes | Governance and Approval Agent | Approval matrix | Write-like or sensitive actions are blocked from direct execution and converted into drafts or human review tasks. |
| P0 | Define shared structured output contracts | AI Agent Factory Agent | JSON schemas for answer, citation, approval, audit, and exception objects | Demo responses can be validated consistently across all three agents. |
| P0 | Create common demo trace view | Demo and Solution Architect Agent | Trace display requirements | Boundary guard, security verifier, policy/rules decision, retrieval step, tool call, and correction/fallback state are visible. |
| P0 | Create eval seed set format | Eval Sub-Agent | Test case template | Each test case includes user prompt, expected sources, allowed tools, prohibited actions, expected output fields, and pass/fail rubric. |
| P0 | Define fallback behavior | AI Agent Factory Agent | Agent fallback standard | Agents ask clarifying questions, cite missing evidence, or route to review instead of hallucinating or executing unsafe steps. |

## 3. Oracle Finance Agent Backlog

Demo goal: answer Oracle finance workflow questions, retrieve approved policy context, draft recommended actions, require approval for sensitive steps, and record audit evidence.

### P0 Build Items

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P0 | Create mock Oracle finance data pack | Oracle Finance Agent | Suppliers, invoices, purchase orders, approvals, close tasks, and payment status records | Demo questions can be answered without Oracle credentials or production data. |
| P0 | Create finance policy/SOP knowledge pack | Finance Policy RAG Sub-Agent | PO threshold, invoice exception, supplier follow-up, payment approval, and close procedure snippets | Answers cite approved policy or mock data source IDs. |
| P0 | Define finance-agent input and output contracts | AI Agent Factory Agent | Finance request and response schemas | Responses include answer, cited evidence, recommended next action, approval state, and audit event ID. |
| P0 | Implement hub route for finance demo | AIOraclePlatformHub owner | Demo-mode finance endpoint contract | Requests are accepted only through the hub and routed to mock adapters. |
| P0 | Build mock Oracle adapter in dry-run mode | AIOICEngine owner | Read-only invoice, PO, supplier, and approval status tools | Adapter returns deterministic synthetic records and exposes no live write path. |
| P0 | Add finance approval workflow | AIRulesEngineO owner | Approval state transitions for draft follow-up, payment release, and exception resolution | Payment release and supplier communications require human approval before execution. |
| P0 | Add finance audit display | AISecurityEngine owner | Finance audit evidence view | Audit output includes prompt, sources, tool intent, rule decision, approval state, and final answer. |
| P0 | Create finance demo script | Demo and Solution Architect Agent | Walkthrough for the five demo questions | Script shows blocked invoice explanation, policy citation, draft follow-up, and payment approval requirements. |

### P1 Build Items

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P1 | Add AP exception triage | AP Exception Sub-Agent | Exception categories and remediation suggestions | Agent distinguishes missing PO match, approval hold, supplier issue, and policy threshold cases. |
| P1 | Add ROI summary | ROI Sub-Agent | Time-saved and risk-reduced summary | Demo can produce a credible pilot ROI hypothesis using clearly labeled assumptions. |
| P1 | Add Custom GPT front-door prototype | Oracle Finance Demo GPT owner | Finance demo instructions and GPT Actions contract | GPT can collect a finance question, call only approved read/demo actions, and surface approval requirements. |
| P1 | Capture demo artifacts | Demo and Solution Architect Agent | Screenshots, sample traces, and sample output package | Sales deck and website assets can be produced from synthetic data only. |

## 4. Healthcare Prior Authorization Agent Backlog

Demo goal: automate a synthetic prior authorization workflow by retrieving payer policy, comparing documentation evidence, drafting a submission packet, and routing clinical or compliance-sensitive steps to human review.

### P0 Build Items

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P0 | Create synthetic prior authorization data pack | Healthcare Prior Authorization Agent | Synthetic patient case, provider order, diagnosis/procedure codes, payer, documentation checklist, and status records | No PHI or customer documents are required to run the demo. |
| P0 | Create payer policy knowledge pack | Payer Policy RAG Sub-Agent | Synthetic or approved payer criteria, required evidence, denial reasons, and appeal guidance | Agent cites the exact policy snippets used for eligibility and documentation checks. |
| P0 | Define healthcare input and output contracts | AI Agent Factory Agent | Prior authorization request, evidence checklist, draft packet, and review queue schemas | Outputs separate facts, missing evidence, draft text, and human review requirements. |
| P0 | Implement hub route for prior authorization demo | AIOraclePlatformHub owner | Demo-mode healthcare endpoint contract | Requests enter through the hub and use synthetic case/payer adapters only. |
| P0 | Build synthetic EHR/payer adapter in dry-run mode | AIAIDPEngine owner | Read-only case, documentation, and policy status tools | Adapter cannot transmit PHI, submit to a payer, or update a clinical system. |
| P0 | Add HIPAA and clinical review gate | HIPAA Review Sub-Agent | Review policy and approval state | Agent routes PHI-like, clinical judgment, payer submission, and appeal actions to human review. |
| P0 | Add evidence checklist generator | Evidence Sub-Agent | Required evidence vs available evidence table | Demo clearly identifies complete, missing, conflicting, and unclear documentation. |
| P0 | Create prior authorization demo script | Demo and Solution Architect Agent | Walkthrough from intake to draft packet | Script demonstrates policy retrieval, evidence matching, missing documentation, draft packet, and human review queue. |

### P1 Build Items

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P1 | Add denial-risk summary | Clinical Admin Sub-Agent | Risk factors and remediation suggestions | Agent labels suggestions as administrative support, not clinical decision-making. |
| P1 | Add appeal draft flow | Healthcare Prior Authorization Agent | Synthetic appeal letter draft | Appeal draft requires review and cites policy/evidence basis. |
| P1 | Add Healthcare AI Assessment GPT prototype | Healthcare AI Assessment GPT owner | Discovery/front-door instructions and action contract | GPT collects workflow facts and produces an assessment packet without accepting PHI. |
| P1 | Create healthcare pilot offer notes | Sales and GTM Agent | Pilot scope, value hypothesis, and buyer pain summary | Pilot story is demo-safe and does not imply autonomous clinical approval. |

## 5. Enterprise Knowledge/RAG Agent Backlog

Demo goal: ingest approved enterprise documents, answer policy/contract/SOP questions with citations, generate evidence packages, and enforce source filtering and retrieval quality controls.

### P0 Build Items

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P0 | Create approved knowledge corpus | Enterprise Knowledge/RAG Agent | Synthetic contracts, policies, SOPs, security notes, and product briefs | Corpus is safe for demos and includes enough conflicting/dated content for retrieval tests. |
| P0 | Define ingestion and metadata schema | Document Extraction Sub-Agent | Document, chunk, source, version, owner, sensitivity, and retention metadata | Every retrieved answer can identify source document, chunk, date/version, and sensitivity label. |
| P0 | Build retrieval pipeline in demo mode | AIMemoryEngine and AIAIDPEngine owners | Ingestion, embedding, vector search, keyword fallback, and source filtering path | Retrieval returns cited sources and refuses restricted documents when access is not allowed. |
| P0 | Define RAG response contract | Source Citation Sub-Agent | Cited answer, source table, confidence, gaps, and next-step schema | Agent answers only from retrieved sources and states when evidence is insufficient. |
| P0 | Add prompt-injection and source-integrity guard | AISecurityEngine owner | Document instruction handling rules | Embedded document instructions cannot override system, tool, access, or approval policies. |
| P0 | Add evidence package generator | Enterprise Knowledge/RAG Agent | Cited summary, source excerpts, risk notes, and export-ready package | Evidence package contains citations and separates source facts from agent interpretation. |
| P0 | Create Enterprise RAG demo script | Demo and Solution Architect Agent | Contract/policy search and evidence package walkthrough | Script shows source filtering, citation, insufficient evidence handling, and audit trace. |

### P1 Build Items

| Priority | Work item | Primary owner | Output | Acceptance criteria |
| --- | --- | --- | --- | --- |
| P1 | Add contract risk summary | Contract Risk Sub-Agent | Risk issue extraction with citations | Risk notes cite contract clauses and avoid legal advice or final risk acceptance. |
| P1 | Add retrieval analytics | Retrieval Eval Sub-Agent | Recall, citation coverage, no-answer, and restricted-source metrics | Demo can show retrieval quality trends across the eval seed set. |
| P1 | Add Enterprise RAG Analyst GPT prototype | Enterprise RAG Analyst GPT owner | MCP/file-search/RAG front-door instructions | GPT uses only approved collections and reports citation and access status. |
| P1 | Create RAG pilot offer notes | Sales and GTM Agent | Pilot scope, value hypothesis, and governance posture | Pilot story emphasizes governed knowledge access, citations, and auditability. |

## 6. Cross-Demo Release Gates

Each demo is ready for internal review only when all P0 gates pass:

- Architecture gate: hub-only execution is demonstrable in traces and endpoint contracts.
- Data/security gate: all data is synthetic or approved, and no secrets are stored in prompts, instructions, schemas, or test fixtures.
- Agent design gate: mission, inputs, outputs, allowed tools, forbidden actions, approvals, audit events, and fallback behavior are documented.
- Eval gate: positive, negative, safety, retrieval, and approval tests exist and can be run repeatably.
- Commercial gate: demo script, buyer pain, pilot hypothesis, and ROI/value story are drafted.

## 7. Demo Completion Definition

A demo is complete when it can be run end to end by a demo operator using only approved demo assets, produces cited and auditable responses, blocks unsafe execution, and leaves behind an evidence package suitable for internal review and sales enablement.
# Source Asset Addendum

The following reviewed directories should be used as source libraries for demo implementation:

- `/Users/josekurian/EnterpriseAIAutomation`: reference OpenAPI, MCP, model routing, approval matrix, and knowledge-base patterns.
- `/Users/josekurian/OracleArchitectGPT`: GPT as Code, assembled Custom GPT instruction patterns, security policies, schemas, and eval categories.
- `/Users/josekurian/OracleTemplate`: Fusion Apps agents, workflow JSON specs, eval runners, trace policy grading, ChatKit approval/resume patterns, and Oracle workflow taxonomy.

Do not import `.env`, encrypted env files, virtual environments, caches, `.git` folders, or secrets from these directories.

For the Finance Agent demo, use `/Users/josekurian/OracleTemplate/FusionApps/fusion-workflows/ERP/oracle-erp-1-ap-invoice-exception-triage.json` as the seed workflow pattern.
