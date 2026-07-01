# AIFusionMigrationEngine

Dry-run foundation platform for Oracle E-Business Suite (EBS) and PeopleSoft migration projects to Oracle Fusion Applications, and Oracle Fusion Applications Administration.

## Purpose

AIFusionMigrationEngine is the foundation for a shared enterprise service that will orchestrate end-to-end migration journeys from legacy Oracle platforms to Oracle Fusion Cloud Applications. The current workspace provides deterministic assessment, local-first model-route metadata, automated field mapping, starter migration artifact generation, and package validation. Cutover management, live Fusion execution, post-migration administration, and fail-closed shared-service enforcement are planned capabilities and must stay behind the approved hub/security/rules controls before any customer pilot.

## Architecture Position

```
                        ┌──────────────────────────────┐
                        │    AIOraclePlatformHub        │
                        │  (Customer Automation Hub)    │
                        └──────────────┬───────────────┘
                                       │
                        ┌──────────────▼───────────────┐
                        │   AIFusionMigrationEngine     │
                        │  EBS → Fusion / PS → Fusion   │
                        │  Fusion Administration        │
                        └────┬────┬────┬────┬────┬─────┘
                             │    │    │    │    │
               ┌─────────────▼┐ ┌─▼───┐ ┌─▼───┐ ┌▼────────────┐
               │  AIOICEngine │ │AIAIDPEngine││AIRules││AIAgentFactory│
               │ (OIC+Fusion) │ │            ││EngineO││             │
               └──────────────┘ └────────────┘└───────┘└─────────────┘
               ┌──────────────┐ ┌─────────────────────────────┐
               │AISecurityEng.│ │AIMemoryEngine               │
               └──────────────┘ └─────────────────────────────┘
```

## Migration Paths Supported

### EBS to Oracle Fusion Applications
| EBS Module | Fusion Target | Migration Method |
|------------|---------------|-----------------|
| Oracle General Ledger | Fusion Financial Management (GL) | FBDI + REST |
| Oracle Payables | Fusion Payables (AP) | FBDI + HDL |
| Oracle Receivables | Fusion Receivables (AR) | FBDI |
| Oracle Fixed Assets | Fusion Fixed Assets (FA) | FBDI |
| Oracle Purchasing | Fusion Procurement (PO) | FBDI + REST |
| Oracle Inventory | Fusion SCM Inventory | REST + FBDI |
| Oracle Order Management | Fusion Order Management | REST |
| Oracle HRMS / Payroll | Fusion HCM / Payroll | HDL + HSDL |
| Oracle Projects | Fusion Project Management (PPM) | REST + FBDI |
| Oracle Manufacturing | Fusion SCM Manufacturing | REST |

### PeopleSoft to Oracle Fusion Applications
| PeopleSoft Module | Fusion Target | Migration Method |
|-------------------|---------------|-----------------|
| PS HCM (Core HR) | Fusion Core HR | HDL |
| PS Payroll | Fusion Payroll | HDL + HSDL |
| PS Benefits | Fusion Benefits | HDL |
| PS Time & Labor | Fusion Time & Labor | HDL |
| PS Talent Management | Fusion Talent Management | REST + HDL |
| PS Financials (GL) | Fusion Financial Management | FBDI |
| PS Financials (AP/AR) | Fusion Payables / Receivables | FBDI |
| PS Asset Management | Fusion Fixed Assets | FBDI |
| PS Procurement | Fusion Procurement | REST + FBDI |

## Shared Enterprise Services Consumed

| Service | Usage in Migration |
|---------|-------------------|
| **AIAgentFactory** | Creates and governs migration AI agents |
| **AISecurityEngine** | Security governance, audit, data masking during migration |
| **AIMemoryEngine** | Migration project state, wave history, field mapping memory |
| **AIRulesEngineO** | Migration validation rules, data quality rules, compliance checks |
| **AIOICEngine** | OIC integration migration, Fusion REST API orchestration |
| **AIAIDPEngine** | FBDI/HDL file processing, data pipeline, medallion staging |
| **AIOraclePlatformHub** | Top-level orchestration for customer migration requests |

## Local Ollama Cost-Control Rules

AIFusionMigrationEngine should use local Ollama first for eligible internal migration work. Hosted fallback requires the normal approval and audit path described in `/Users/josekurian/AIStartUpEngine/Operations/SharedServices/AI_Automation_Environment_And_Shared_Services.md`.

| Migration workload | Local model |
| --- | --- |
| Extraction, code, reasoning, mapping | `phi4:14b` |
| Migration summaries and run reports | `llama3.1:latest` |
| Module classification and routing | `llama3.2:3b` |
| Local retrieval and memory embeddings | `nomic-embed-text` |

Paid hosted models should be used only when an approved workflow needs hosted tools, web/file search, larger context, or customer-facing quality. Every model call should record provider, model, task type, and fallback reason in run metadata.

## Current Implementation Status

Implemented in this workspace:

- Assessment analyzers for EBS and PeopleSoft.
- Assessment API and local console on port `8120`.
- Field mapping preview and persistence APIs with prebuilt EBS/PeopleSoft mapping profiles for GL, AP, HRMS, and Core HR.
- Mapping-driven starter migration artifact packages for FBDI CSV and HDL `.dat` files.
- Starter migration package validation reports for manifest, file presence, row counts, and review gates.
- HDL and FBDI artifact builder foundations.
- Fusion module catalog configuration.

Planned but not yet implemented as runnable modules:

- Field mapping approval workflow integration, value-set loaders, and full module coverage.
- Cutover, rollback, parallel-run, monitoring, testing, and Fusion administration service modules.
- Persistent project registry beyond assessment artifacts.
- Shared-service API calls to AISecurityEngine, AIRulesEngineO, AIMemoryEngine, AIAgentFactory, AIOICEngine, and AIAIDPEngine.

## Runnable Support Matrix

| Area | Current status | Production gap |
| --- | --- | --- |
| EBS and PeopleSoft assessment | Runnable through `POST /v1/assess` and local analyzers. | Add source connectors, tenant isolation, and shared-service audit events. |
| Field mapping | Runnable through `POST /v1/mappings/preview` and persisted through `POST /v1/mappings`, with list/get APIs, prebuilt GL/AP/Core HR profiles, custom-field classification, review flags, and route/audit metadata. | Add full module coverage, value-set loaders, and shared-service approval integration. |
| HDL builder | Foundation support for Worker, Assignment, Salary, selected object validation, mapping-driven `.dat` starter files, and package validation. | Add full Oracle object schemas, masking hooks, load packaging, and error re-run workflow. |
| FBDI builder | Foundation support for selected GL, AP, AR, FA, PO, supplier headers, mapping-driven CSV starter files, and package validation. | Add complete template coverage, business validation rules, zip packaging, and import-status reconciliation. |
| Model routing | Local-first route selection is enforced for assessment and mapping workflows, hosted routes require approval metadata, and route/audit metadata is emitted with reports. | Extend the same policy checks to future cutover, testing, and administration workflows. |
| Security/compliance | Baseline policy and environment flags are documented. | Add API auth, RBAC, masking adapter, prompt-injection checks, and audit sink. |
| Parallel run and cutover | Planned module scaffolds and artifact folders exist. | Implement reconciliation, exception queue, sign-off record, rollback plan, and cutover readiness checks. |
| Shared-engine integration | URLs are surfaced in health output. | Replace stubs with AIOraclePlatformHub, AISecurityEngine, AIRulesEngineO, AIMemoryEngine, AIOICEngine, and AIAIDPEngine adapters. |

## Target Capabilities

The capabilities below describe the target platform. See the runnable support matrix above for what is implemented, partially implemented, cataloged, or planned in this workspace today.

### 1. Migration Assessment `implemented`
- Source system discovery (EBS, PeopleSoft)
- Module inventory and dependency mapping
- Customization catalog (RICE objects: Reports, Interfaces, Conversions, Extensions)
- Data volume analysis and complexity scoring
- Fusion readiness score per module
- Wave plan recommendation

### 2. Intelligent Field Mapping `partially implemented`
- EBS-to-Fusion field mapping profiles for GL, AP, and HRMS.
- PeopleSoft-to-Fusion field mapping profiles for Core HR, GL, and AP.
- Transformation and review flags for direct, lookup, derive, and cross-reference mappings.
- Custom field classification for DFF/KFF/custom-field candidates.
- Persisted mapping artifacts with list and retrieve APIs.
- Route and audit metadata emitted with every mapping preview and persisted report.

### 3. Data Migration Engine `partially implemented`
- **HDL (HCM Data Loader)**: builder foundation for selected Worker, Assignment, and Salary records.
- **FBDI (File-Based Data Import)**: workbook builder foundation with selected GL/AP/AR/FA/PO/Supplier headers.
- Mapping reports can generate starter FBDI CSV or HDL `.dat` packages with manifest and review files.
- Starter package validation checks manifest presence, declared files, row counts, and review gates.
- **HSDL (HCM Spreadsheet Data Loader)**: planned.
- **Fusion REST APIs**: planned; live Fusion calls must stay behind hub/security/rules approvals.
- Data masking for non-production environments: planned shared-service adapter.
- Parallel wave processing: planned.
- Error handling and re-run capability: planned.

### 4. Fusion Module Support `cataloged`
- **HCM**: Core HR, Payroll, Benefits, Absence, T&L, Talent, Recruiting, Learning
- **ERP**: GL, AP, AR, FA, Cash Management, Tax, Subledger Accounting
- **SCM**: Procurement, Inventory, Order Management, Manufacturing, PLM
- **EPM**: Planning, Budgeting, Financial Consolidation
- **CX**: Sales, Service, Field Service

### 5. Cutover Management `planned`
- Wave-based cutover plan generation
- Pre-cutover checklist (data freeze, legacy close, parallel run)
- Day-of cutover runbook
- Hypercare support playbook
- Rollback procedures

### 6. Migration Testing `planned`
- Starter artifact package validation is implemented for manifest, file presence, row count, path scope, and review-gate checks.
- Data volume reconciliation (source vs. target counts)
- Financial balance validation
- Business process smoke tests
- Integration regression tests
- UAT test script generation

### 7. Fusion Administration `planned`
- Security role migration (EBS responsibilities → Fusion roles)
- Workflow configuration (AME → Fusion Approvals Management)
- Reporting migration (BI Publisher, OTBI)
- Scheduled process management
- Environment management (DEV/TEST/PROD)

## Quick Start

```bash
cd /Users/josekurian/AIStartUpEngine/AIFusionMigrationEngine
cp .env.sample .env
# Keep EXECUTION_MODE=DRY_RUN unless a human-approved pilot requires otherwise.
# Add source and Fusion credentials only in your local .env or a secrets manager.
./scripts/setup.sh

# Start API
bash scripts/startAll.sh
```

Open http://localhost:8120 for the Migration Console.

Assessment currently runs through `POST /v1/assess`; field mapping previews run through `POST /v1/mappings/preview`; persisted mapping reports use `POST /v1/mappings`, `GET /v1/mappings`, and `GET /v1/mappings/{mapping_id}`. Starter migration packages are generated with `POST /v1/mappings/{mapping_id}/artifact-package` and validated with `POST /v1/migration-packages/{package_id}/validate`. See http://localhost:8120/docs after starting the API.

## Directory Structure

```
AIFusionMigrationEngine/
├── aifusionmigrationengine/      # Core Python package
│   ├── assessment/               # Source system discovery & scoring
│   ├── mapping/                  # EBS/PS → Fusion field mapping engine
│   ├── migration/                # HDL and FBDI builder foundations
│   ├── modules/                  # Planned Fusion module-specific logic
│   │   ├── hcm/                  # Planned HCM migration handlers
│   │   ├── erp/                  # Planned ERP migration handlers
│   │   ├── scm/                  # Planned SCM migration handlers
│   │   ├── epm/                  # Planned EPM migration handlers
│   │   └── cx/                   # Planned CX migration handlers
│   ├── cutover/                  # Planned cutover planning & execution
│   ├── testing/                  # Planned validation & UAT tooling
│   ├── admin/                    # Planned Fusion administration utilities
│   ├── integrations/             # Planned OIC & legacy integration migration
│   ├── agents/                   # AI migration agents
│   └── api.py                    # FastAPI migration console
├── config/                       # Module catalogs, rules, mappings
├── data/                         # RICE templates, HDL/FBDI templates
│   ├── ebs_templates/
│   ├── peoplesoft_templates/
│   └── fusion_templates/
├── docs/                         # Migration guides
├── registry/                     # Migration project registry
├── artifacts/                    # Generated migration artifacts
├── tests/                        # Test suite
└── scripts/                      # Automation scripts
```

## Port
Default API port: **8120**
