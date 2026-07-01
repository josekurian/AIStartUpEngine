from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "Docs/HybridGenAI_Phase2_Project_Expansion_Implementation_Plan.docx"


BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(11, 37, 69)
GRAY_FILL = "F2F4F7"
BLUE_FILL = "E8EEF5"
RISK_FILL = "FCE4D6"
OK_FILL = "E2F0D9"
WHITE = RGBColor(255, 255, 255)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_width(table, widths):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")

    grid = tbl.tblGrid
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        tbl.insert(0, grid)
    for child in list(grid):
        grid.remove(child)
    for w in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(w))
        grid.append(col)

    for row in table.rows:
        for i, cell in enumerate(row.cells):
            set_cell_width(cell, widths[i])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_keep_with_next(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    keep = OxmlElement("w:keepNext")
    p_pr.append(keep)


def add_hyperlink_style(doc):
    styles = doc.styles
    if "Muted" not in styles:
        style = styles.add_style("Muted", 1)
        style.font.name = "Calibri"
        style.font.size = Pt(9)
        style.font.color.rgb = RGBColor(89, 89, 89)


def style_doc(doc):
    sec = doc.sections[0]
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    sec.left_margin = Inches(1)
    sec.right_margin = Inches(1)
    sec.header_distance = Inches(0.492)
    sec.footer_distance = Inches(0.492)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for name, size, color, before, after in [
        ("Title", 22, INK, 0, 6),
        ("Subtitle", 11, RGBColor(89, 89, 89), 0, 10),
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    add_hyperlink_style(doc)


def add_footer(section):
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = footer.add_run("HybridGenAI Phase 2 Expansion Plan")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(89, 89, 89)


def para(doc, text="", style=None, bold_label=None):
    p = doc.add_paragraph(style=style)
    if bold_label:
        r = p.add_run(bold_label)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.167
        p.add_run(item)


def numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.167
        p.add_run(item)


def add_table(doc, headers, rows, widths, header_fill=GRAY_FILL):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.color.rgb = INK
        set_cell_shading(c, header_fill)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            cells[i].paragraphs[0].add_run(str(val))
    set_table_width(table, widths)
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.10
                for run in p.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9)
    doc.add_paragraph()
    return table


def callout(doc, title, body, fill=BLUE_FILL):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    set_table_width(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    r.bold = True
    r.font.color.rgb = INK
    r.font.size = Pt(10)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(2)
    p2.add_run(body)
    for para_ in cell.paragraphs:
        for run in para_.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(10)
    doc.add_paragraph()


def main():
    doc = Document()
    style_doc(doc)
    add_footer(doc.sections[0])

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.add_run("Phase 2 Project Expansion Implementation Plan")
    sub = doc.add_paragraph(style="Subtitle")
    sub.add_run("HybridGenAI Oracle Enterprise AI Migration Platform | AI Supervisor, Agent Workflows, Security, Monitoring, and EBS-Fusion Parallel Run Architecture")
    meta = doc.add_paragraph(style="Muted")
    meta.add_run("Prepared for: Jose Kurian | Role: Oracle Enterprise Architect | Date: June 23, 2026 | Workspace: AIStartUpEngine")

    callout(
        doc,
        "Executive Direction",
        "Phase 2 turns the current Oracle AI automation foundation into a supervised, production-oriented migration and optimization platform. The AI Supervisor Agent coordinates specialist agents, keeps local Ollama routes first for eligible work, enforces security approval gates, and monitors migration readiness, EBS/Fusion parallel runs, and production health.",
    )

    doc.add_heading("1. Phase 2 Objectives", level=1)
    bullets(
        doc,
        [
            "Establish an AI Supervisor Agent that supervises architecture, security, migration, monitoring, QA, documentation, and optimization agents.",
            "Detect, prioritize, and safely fix project errors across shared engine documentation, configuration, workflows, and migration runbooks.",
            "Add enterprise migration capabilities for EBS and Fusion Applications data synchronization, reconciliation, and parallel-run controls.",
            "Implement security and compliance requirements for customer data protection, approval gates, auditability, segregation of duties, and evidence generation.",
            "Add production live monitoring for hub, engine, workflow, integration, model, security, and migration data health.",
            "Expand utility AI Agents and AI Workflows for large Oracle migration projects, optimization cycles, cutover, hypercare, and continuous improvement.",
        ],
    )

    doc.add_heading("2. Current Foundation", level=1)
    add_table(
        doc,
        ["Asset", "Current Role", "Phase 2 Expansion"],
        [
            ["AIOraclePlatformHub", "Customer request gateway, workflow state, audit, readiness, metrics, adapter registry.", "Control plane for supervisor routing, live monitoring, engine health, production workflow governance, and customer-safe orchestration."],
            ["AIFusionMigrationEngine", "EBS/PeopleSoft to Fusion assessment, mapping, migration tooling, cutover support.", "Migration command center for EBS/Fusion parallel runs, data sync, reconciliation, migration wave control, and hypercare."],
            ["AIAgentFactory", "Agent contracts, prompt packages, agent registry, tool registry, release governance.", "Factory for supervisor-managed specialist agents, agent versioning, eval fixtures, and release promotion."],
            ["AISecurityEngine", "Approval workflows, security governance, audit, privacy, compliance evidence.", "Security and compliance enforcement for AI actions, migration data handling, SoD, PII/PHI masking, and production exceptions."],
            ["AIRulesEngineO", "Deterministic policy, rule evaluation, guardrails, approvals.", "Policy decision point for route selection, data sync validation, parallel-run tolerances, and automated remediation boundaries."],
            ["AIMemoryEngine", "Memory, retrieval, context compression, retention, audit.", "Migration knowledge memory, error pattern library, run history, reconciliation exceptions, and approved SOP retrieval."],
            ["AIOICEngine", "Oracle Integration Cloud and Fusion execution/dry-run layer.", "OIC sync orchestration, integration retry evidence, Fusion REST execution adapter, and dry-run-to-live promotion path."],
            ["AIAIDPEngine", "Oracle AI Data Platform, RAG, SQL, catalog, MCP Gateway.", "Data pipeline, catalog, SQL validation, medallion staging, data quality dashboards, and analytical reconciliation support."],
        ],
        [1900, 3150, 4310],
    )

    doc.add_page_break()
    doc.add_heading("3. Target Phase 2 Architecture", level=1)
    para(
        doc,
        "Phase 2 uses AIOraclePlatformHub as the single entry point. The AI Supervisor Agent runs inside the controlled hub boundary and delegates to specialized agents through AIAgentFactory contracts. AISecurityEngine and AIRulesEngineO remain mandatory policy gates before sensitive actions, hosted-model fallback, connector changes, production writes, or customer data exposure.",
    )
    callout(
        doc,
        "Control Boundary",
        "No AI Agent may write to customer systems, change production settings, send external communications, or route customer confidential data to a new provider without explicit approval and audit evidence.",
        fill=OK_FILL,
    )
    add_table(
        doc,
        ["Layer", "Responsibilities", "Primary Engines"],
        [
            ["Command and supervision", "Supervisor planning, agent delegation, run state, exception routing, human approvals.", "AIOraclePlatformHub, AIAgentFactory"],
            ["Governance and policy", "Security checks, risk classification, SoD, PII/PHI controls, route/fallback approvals.", "AISecurityEngine, AIRulesEngineO"],
            ["Migration execution", "Assessment, mapping, data load packages, cutover, parallel run, hypercare.", "AIFusionMigrationEngine, AIOICEngine"],
            ["Data and memory", "Catalog, RAG, source/target reconciliation, exception memory, approved SOP retrieval.", "AIAIDPEngine, AIMemoryEngine"],
            ["Monitoring and optimization", "Metrics, traces, alerts, evals, error remediation, model cost controls.", "AIOraclePlatformHub, AIMemoryEngine, AIRulesEngineO"],
        ],
        [2000, 4450, 2910],
    )

    doc.add_heading("4. AI Agent Operating Model", level=1)
    add_table(
        doc,
        ["Agent", "Mission", "Supervised Actions", "Approval Boundary"],
        [
            ["AI Supervisor Agent", "Coordinate all agents, prioritize errors, assign remediation, maintain project health.", "Daily health review, backlog creation, routing decisions, quality checks, escalation.", "Cannot approve its own production changes or bypass security."],
            ["Architecture Agent", "Design platform features, integration patterns, migration extensions, and engine contracts.", "Design docs, sequence flows, API contract updates, capability maps.", "Architecture changes require founder or enterprise architect approval."],
            ["Security and Compliance Agent", "Enforce governance, privacy, audit, SoD, and compliance requirements.", "Risk reviews, control mapping, evidence packets, policy checks.", "Customer data and production security changes require human approval."],
            ["Migration Data Sync Agent", "Manage EBS/Fusion data synchronization design, mapping, deltas, and replay logic.", "Sync plans, reconciliation rules, mapping gap reports, exception routing.", "Cannot run production sync without approved credentials and cutover window."],
            ["Parallel Run Reconciliation Agent", "Compare EBS and Fusion outputs during parallel operations.", "Balance checks, transaction counts, payroll/finance variance analysis, exception queues.", "Variance tolerance changes require business owner approval."],
            ["Production Monitoring Agent", "Watch system health, workflow status, integration failures, latency, and alerts.", "Health checks, dashboards, incident summaries, alert routing.", "Cannot auto-remediate high-risk production issues without approval."],
            ["Test and QA Agent", "Build and run test plans for migrations, workflows, data, security, and integrations.", "Regression suites, UAT scripts, smoke tests, defect triage.", "Test promotion gates require release owner approval."],
            ["Optimization Agent", "Reduce cost, latency, context waste, and workflow friction.", "Local model routing, prompt cleanup, retrieval tuning, cache suggestions.", "Provider or retention-mode changes require approval."],
            ["Documentation Agent", "Keep architecture, runbooks, SOPs, evidence, and release notes current.", "Doc updates, traceability tables, implementation notes.", "Customer-facing claims require review."],
            ["Release and Change Agent", "Package controlled releases, change tickets, rollback plans, and deployment notes.", "Release readiness, migration scripts, rollback criteria.", "Production release approval remains human-owned."],
        ],
        [1700, 2600, 3150, 1910],
    )

    doc.add_heading("5. AI Workflow Catalog", level=1)
    add_table(
        doc,
        ["Workflow", "Trigger", "Steps", "Outputs"],
        [
            ["Daily Supervisor Health Run", "Scheduled daily at 7:00 AM Central.", "Inspect docs/configs, scan known errors, check model routing, review open risks, assign specialist agents.", "Supervisor report, prioritized backlog, safe fixes, escalation list."],
            ["Security and Compliance Review", "New feature, connector, migration data path, or production workflow.", "Classify data, check approvals, verify SoD, confirm audit logging, create evidence packet.", "Security decision, required controls, approval record."],
            ["EBS-to-Fusion Sync Planning", "Migration wave setup or parallel run start.", "Read source inventory, map objects, define delta strategy, set reconciliation criteria.", "Sync design, runbook, mapping exceptions, test plan."],
            ["Parallel Run Reconciliation", "Daily during parallel run.", "Compare EBS/Fusion counts, balances, exceptions, workflows, and integration status.", "Variance report, exception queue, go/no-go recommendation."],
            ["Production Monitoring and Incident Triage", "Continuous monitoring or alert event.", "Collect metrics, classify severity, identify impacted engine/workflow, propose remediation.", "Incident summary, recommended action, approval request if needed."],
            ["Optimization Sprint", "Weekly or after repeated defects.", "Analyze cost, latency, prompts, retrieval, tool errors, and model routes.", "Optimization backlog, implemented low-risk fixes, eval plan."],
            ["Release Readiness Review", "Before each phase release.", "Run tests, verify docs, check security gates, validate rollback plan.", "Release readiness score, blockers, approval packet."],
        ],
        [1900, 1900, 3550, 2010],
    )

    doc.add_heading("6. EBS and Fusion Applications Synchronization", level=1)
    para(
        doc,
        "Phase 2 must support controlled synchronization between Oracle E-Business Suite and Oracle Fusion Applications for migration waves and parallel runs. The design separates planning, extraction, transformation, loading, reconciliation, and business approval so that production data movement remains auditable and reversible.",
    )
    add_table(
        doc,
        ["Capability", "Design Requirement", "Primary Agent / Engine"],
        [
            ["Source inventory", "Capture EBS modules, tables, concurrent programs, responsibilities, interfaces, customizations, and data volumes.", "Migration Data Sync Agent / AIFusionMigrationEngine"],
            ["Object mapping", "Map EBS entities to Fusion objects, REST resources, FBDI templates, HDL objects, and reference data dependencies.", "Architecture Agent / AIFusionMigrationEngine"],
            ["Delta capture", "Use timestamp, sequence, audit, CDC, or extract-window strategy per module; document gaps and replay rules.", "Migration Data Sync Agent"],
            ["Transformation", "Apply value-set, ledger, BU, supplier, customer, employee, role, DFF/KFF, and reference-data transformations.", "AIFusionMigrationEngine / AIRulesEngineO"],
            ["Load orchestration", "Use FBDI, HDL, HSDL, Fusion REST, and OIC integrations with dry-run evidence before live execution.", "AIOICEngine / AIFusionMigrationEngine"],
            ["Reconciliation", "Compare record counts, balances, payroll results, invoice status, supplier/customer records, and integration events.", "Parallel Run Reconciliation Agent / AIAIDPEngine"],
            ["Exception handling", "Route mapping gaps, rejected loads, duplicate records, and balance variances to owner queues.", "AI Supervisor Agent / AIMemoryEngine"],
            ["Parallel-run governance", "Define tolerance thresholds, business signoff, cutover freeze, rollback criteria, and hypercare metrics.", "Security and Compliance Agent / AIRulesEngineO"],
        ],
        [1900, 4850, 2610],
    )

    doc.add_heading("7. Production Live Monitoring", level=1)
    bullets(
        doc,
        [
            "Monitor hub health, engine readiness, API latency, queue depth, failed workflows, dead-letter events, connector failures, model-call failures, and approval backlog.",
            "Monitor migration health: extract status, load package generation, Fusion import status, OIC integration runs, reconciliation variance, rejected records, and replay attempts.",
            "Monitor security health: unusual data access, blocked actions, prompt-injection flags, unapproved provider fallback attempts, PII/PHI detection, and audit-log completeness.",
            "Monitor cost and model routing: local Ollama usage, hosted fallback requests, token estimates, repeated prompt failures, and cache hit rates.",
            "Create dashboards for executive status, migration wave status, production incidents, security/compliance evidence, and data reconciliation.",
        ],
    )
    add_table(
        doc,
        ["Signal", "Alert Level", "Response"],
        [
            ["Hub or core engine unavailable", "P1", "Pause new workflow starts, notify owner, run health diagnostics, open incident record."],
            ["Production write attempted without approval", "P0", "Block action, notify security owner, preserve audit evidence, require manual review."],
            ["Parallel-run variance above tolerance", "P1", "Block go-live recommendation, route to reconciliation owner, generate variance evidence."],
            ["EBS/Fusion sync job failed", "P1/P2", "Classify business impact, retry only when safe, preserve failed payload references."],
            ["Local model failure", "P3", "Return blocked or request approved hosted fallback; do not silently switch provider."],
            ["Audit log gap", "P1", "Stop affected workflow promotion and create compliance remediation task."],
        ],
        [2600, 1300, 5460],
    )

    doc.add_heading("8. Security and Compliance Requirements", level=1)
    add_table(
        doc,
        ["Control Area", "Phase 2 Requirement", "Evidence"],
        [
            ["Identity and access", "Role-based access for agents, operators, reviewers, and customer users; least privilege for connectors.", "Access matrix, approval records, connector scope inventory."],
            ["Segregation of duties", "No single AI Agent can propose, approve, and execute a sensitive production change.", "SoD rule catalog, workflow traces."],
            ["Data protection", "Mask PII/PHI in non-production, classify customer data, restrict hosted model routing.", "Masking logs, data-classification decisions."],
            ["Auditability", "Record prompt, source data references, tool intent, selected model, route reason, approval decision, and outcome.", "Audit JSONL, dashboard export, evidence packet."],
            ["Change management", "Release plans, rollback plans, test evidence, security review, and human approval before production promotion.", "Release checklist, test reports, approval record."],
            ["Compliance mapping", "Maintain control mapping for SOC 2-style controls, Oracle access controls, privacy requirements, and customer-specific policies.", "Control matrix, exception register."],
            ["Prompt and tool safety", "Treat retrieved/web/customer content as data, not instructions; block suspicious tool directives.", "Prompt-injection alerts, blocked-action log."],
            ["Retention", "Define retention windows for migration logs, exception memory, audit events, and customer data extracts.", "Retention policy, deletion evidence."],
        ],
        [1900, 5050, 2410],
    )

    doc.add_heading("9. Local Model and Cost Strategy", level=1)
    para(
        doc,
        "The AI Supervisor and specialist agents must use the approved local model routing baseline before paid hosted models whenever the work is internal-only and does not require hosted tools, live web/file search, larger context, or customer-facing quality.",
    )
    add_table(
        doc,
        ["Route", "Model", "Use"],
        [
            ["Reasoning, extraction, code", "phi4:14b", "Mapping analysis, code review, migration reasoning, internal architecture planning."],
            ["Summarization", "llama3.1:latest", "Supervisor reports, migration summaries, incident recaps, document condensation."],
            ["Classification and routing", "llama3.2:3b", "Agent routing, risk pre-checks, tagging, triage, defect classification."],
            ["Embeddings", "nomic-embed-text", "Local retrieval, migration memory, SOP search, exception knowledge base."],
        ],
        [2400, 2100, 4860],
    )

    doc.add_heading("10. Phased Implementation Plan", level=1)
    add_table(
        doc,
        ["Phase", "Timeframe", "Scope", "Exit Criteria"],
        [
            ["2.0 Supervisor Activation", "Week 1", "Activate daily AI Supervisor schedule, define agent contracts, add backlog taxonomy, confirm local model routes.", "Daily supervisor run active; agent catalog approved; route logging standard defined."],
            ["2.1 Error and Optimization Baseline", "Weeks 1-2", "Scan shared engine docs/configs, identify broken references, duplicate rules, missing controls, test gaps, and unsafe assumptions.", "Prioritized defect backlog; P0/P1 remediations assigned; low-risk doc fixes complete."],
            ["2.2 Security and Compliance Foundation", "Weeks 2-4", "Implement control matrix, approval rules, SoD boundaries, data classification, retention, audit evidence templates.", "Security gate checklist complete; approval workflow integrated into project runbooks."],
            ["2.3 Migration Data Sync Architecture", "Weeks 3-6", "Design EBS/Fusion sync patterns, object mapping, delta capture, transformation rules, replay strategy, and reconciliation model.", "Approved sync architecture; module-level mapping plan; reconciliation tolerance framework."],
            ["2.4 Parallel Run Workflows", "Weeks 5-8", "Build finance/HCM parallel-run workflows, variance reports, exception queues, and business signoff gates.", "Parallel-run dry run passes with sample data; variance report generated."],
            ["2.5 Production Monitoring Layer", "Weeks 6-9", "Add dashboards, alerts, health checks, incident triage, model-route monitoring, and audit completeness checks.", "Monitoring dashboard live; alert matrix tested; incident runbook approved."],
            ["2.6 Release and Hypercare Package", "Weeks 8-10", "Package release readiness, rollback, cutover, hypercare, customer evidence, and support workflows.", "Release gate passed; hypercare playbook ready; customer pilot package prepared."],
            ["2.7 Continuous Optimization", "Ongoing", "Weekly optimization cycles for prompts, retrieval, model routes, workflow performance, test coverage, and security drift.", "Optimization report produced weekly; approved changes tracked to outcomes."],
        ],
        [1500, 1350, 4410, 2100],
    )

    doc.add_heading("11. Implementation Backlog", level=1)
    add_table(
        doc,
        ["Priority", "Work Item", "Owner Agent", "Definition of Done"],
        [
            ["P0", "Create AI Supervisor operating contract and daily run output format.", "AI Supervisor Agent", "Contract and report template approved."],
            ["P0", "Define production write and hosted fallback approval gates.", "Security and Compliance Agent", "Policy rules mapped in AIRulesEngineO and approval docs."],
            ["P0", "Create EBS/Fusion parallel-run data domain model.", "Migration Data Sync Agent", "Core entities, keys, dependencies, and tolerances documented."],
            ["P1", "Add monitoring signal catalog and alert severity matrix.", "Production Monitoring Agent", "Dashboard and incident fields defined."],
            ["P1", "Build reconciliation workflow for GL/AP/HCM sample domains.", "Parallel Run Reconciliation Agent", "Sample variance report produced."],
            ["P1", "Create migration exception memory and error pattern library.", "AIMemoryEngine Agent", "Exception taxonomy and retrieval indexes defined."],
            ["P2", "Add release readiness and hypercare workflow.", "Release and Change Agent", "Readiness checklist and rollback triggers approved."],
            ["P2", "Expand documentation automation for runbooks and evidence packets.", "Documentation Agent", "Docs generated from workflow metadata."],
        ],
        [900, 3650, 2100, 2710],
    )

    doc.add_heading("12. Acceptance Criteria", level=1)
    bullets(
        doc,
        [
            "AI Supervisor Agent runs on schedule and produces a prioritized report with completed actions, risks, and next steps.",
            "All high-risk AI actions route through AIOraclePlatformHub with AISecurityEngine and AIRulesEngineO checks.",
            "Local Ollama routing is used first for eligible internal tasks, and model-route metadata is logged.",
            "EBS/Fusion sync architecture supports extract, transform, load, replay, reconciliation, exception handling, and parallel-run approval.",
            "Production monitoring covers hub, engines, workflows, integrations, model routing, security events, and audit completeness.",
            "Security and compliance requirements are documented with evidence artifacts and owner approvals.",
            "Release readiness includes test evidence, rollback plan, cutover plan, and hypercare plan.",
        ],
    )

    doc.add_heading("13. Immediate Next Steps", level=1)
    numbered(
        doc,
        [
            "Review and approve the Phase 2 AI Agent catalog and workflow boundaries.",
            "Confirm the daily AI Supervisor run cadence and escalation recipient list.",
            "Select first migration domain for parallel-run design, recommended: Finance GL/AP or HCM Worker/Payroll.",
            "Create sample EBS and Fusion datasets for sync, reconciliation, and exception testing.",
            "Add release gates and start Phase 2.0/2.1 with documentation and configuration corrections before live connector work.",
        ],
    )

    doc.add_page_break()
    doc.add_heading("Appendix A. Supervisor Report Template", level=1)
    add_table(
        doc,
        ["Section", "Required Content"],
        [
            ["Run summary", "Date, scope, engines checked, workflows checked, model routes used."],
            ["Completed actions", "Low-risk corrections completed during the run."],
            ["Findings", "P0/P1/P2/P3 findings with file paths, engine, severity, and recommended owner."],
            ["Security notes", "Blocked actions, approval needs, provider fallback requests, data-classification issues."],
            ["Migration notes", "Sync/reconciliation issues, mapping gaps, parallel-run blockers, load failures."],
            ["Next steps", "Owner, due date, acceptance criteria, and approval requirement."],
        ],
        [2400, 6960],
    )

    doc.add_heading("Appendix B. Production Monitoring Minimum Signals", level=1)
    add_table(
        doc,
        ["Domain", "Minimum Signals"],
        [
            ["Platform", "Hub uptime, engine readiness, API latency, queue depth, dead-letter count, workflow duration."],
            ["Security", "Approval backlog, blocked writes, PII/PHI detections, prompt injection flags, audit gaps."],
            ["Migration", "Extract count, load count, rejected records, reconciliation variance, replay count, cutover blockers."],
            ["Integration", "OIC run status, Fusion REST status, retry count, connector auth failures, rate-limit events."],
            ["Model", "Local model success/failure, hosted fallback request, route reason, cost estimate, eval failures."],
            ["Operations", "Open incidents, SLA breaches, unresolved P0/P1 findings, release blockers, hypercare tickets."],
        ],
        [2200, 7160],
    )

    doc.add_heading("Appendix C. Document Control", level=1)
    add_table(
        doc,
        ["Field", "Value"],
        [
            ["Document owner", "Oracle Enterprise Architect / HybridGenAI Founder"],
            ["Primary approval", "Founder and security owner before production-impacting changes."],
            ["Review cadence", "Weekly during Phase 2 implementation; daily during active parallel runs."],
            ["Version", "1.0"],
            ["Date", "June 23, 2026"],
        ],
        [2400, 6960],
    )

    doc.save(OUT)


if __name__ == "__main__":
    main()
