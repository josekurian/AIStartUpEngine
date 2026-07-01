"""AIFusionMigrationEngine FastAPI application.

Migration Console at http://localhost:8120
"""
from __future__ import annotations
import json
import os
from datetime import datetime, UTC
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from aifusionmigrationengine import __version__, FUSION_MODULES, SOURCE_SYSTEMS
from aifusionmigrationengine.agents.assessment_agent import (
    AssessmentAgent, AssessmentRequest,
)
from aifusionmigrationengine.mapping.field_mapper import (
    FieldMappingEngine,
    FieldMappingRequest,
    SourceField,
)
from aifusionmigrationengine.mapping.repository import FieldMappingRepository
from aifusionmigrationengine.migration.artifact_package import (
    MigrationArtifactPackageBuilder,
)
from aifusionmigrationengine.migration.package_validator import (
    MigrationPackageValidator,
)
from aifusionmigrationengine.model_routing import ModelRoutePolicyError

# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="AIFusionMigrationEngine",
    version=__version__,
    description="AI-powered EBS / PeopleSoft → Oracle Fusion Applications migration platform",
)

_agent = AssessmentAgent()
_mapping_engine = FieldMappingEngine()
_mapping_repository = FieldMappingRepository()
_artifact_package_builder = MigrationArtifactPackageBuilder()
_package_validator = MigrationPackageValidator()
_registry: list[dict[str, Any]] = []  # In-process migration project registry
_STARTUP_ROOT = Path(__file__).resolve().parents[2]
_MARKETPLACE_ROOT = _STARTUP_ROOT / "MarketPlace"


def _load_json_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _read_agent_title(agent_dir: Path) -> str:
    readme = agent_dir / "README.md"
    if not readme.exists():
        return agent_dir.name
    first_line = readme.read_text(encoding="utf-8").splitlines()[0].strip()
    if " - OpenAI " in first_line:
        return first_line.split(" - OpenAI ", 1)[1].strip()
    if first_line.startswith("# "):
        return first_line[2:].strip()
    return agent_dir.name


def _marketplace_agents() -> list[dict[str, Any]]:
    agents: list[dict[str, Any]] = []
    if not _MARKETPLACE_ROOT.exists():
        return agents

    for agent_dir in sorted(p for p in _MARKETPLACE_ROOT.iterdir() if p.is_dir() and p.name.startswith("HG-")):
        phase_statuses = [_load_json_file(agent_dir / f"phase{i}" / "STATUS.json") for i in range(1, 7)]
        completed_phases = sum(1 for status in phase_statuses if status)
        compliance_dir = agent_dir / "compliance"
        security_ready = (compliance_dir / "SECURITY_AND_COMPLIANCE_VERIFICATION.md").exists()
        readiness_ready = (compliance_dir / "READINESS_DECISION.md").exists()
        preferred_demo_guide = agent_dir / f"{agent_dir.name}_Oracle_Demo_Preparation_Guide.docx"
        demo_guides = [preferred_demo_guide] if preferred_demo_guide.exists() else sorted(agent_dir.glob("OpenAI-*.docx"))
        suite = agent_dir.name.split("-")[1] if len(agent_dir.name.split("-")) > 1 else "Fusion"

        agents.append({
            "agent_id": agent_dir.name,
            "suite": suite,
            "name": _read_agent_title(agent_dir),
            "status": "Package ready" if completed_phases == 6 and security_ready and readiness_ready else "In progress",
            "completed_phases": completed_phases,
            "total_phases": 6,
            "security_compliance_ready": security_ready,
            "readiness_decision_ready": readiness_ready,
            "demo_guide": str(demo_guides[0]) if demo_guides else None,
            "package_path": str(agent_dir),
            "manifest": str(agent_dir / "agent_manifest_openai.yaml"),
            "validation_script": str(agent_dir / "scripts" / "verify_openai_package.py"),
        })
    return agents


def _marketplace_catalog() -> dict[str, Any]:
    agents = _marketplace_agents()
    return {
        "catalog": "HybridGenAI Startup Marketplace AI Agents",
        "source": str(_MARKETPLACE_ROOT),
        "summary": {
            "total_agents": len(agents),
            "package_ready": sum(1 for agent in agents if agent["status"] == "Package ready"),
            "security_compliance_ready": sum(1 for agent in agents if agent["security_compliance_ready"]),
            "demo_guides_ready": sum(1 for agent in agents if agent["demo_guide"]),
            "suites": sorted({agent["suite"] for agent in agents}),
        },
        "agents": agents,
    }


def _marketplace_console_html() -> str:
    catalog = _marketplace_catalog()
    rows = []
    for agent in catalog["agents"]:
        ready_class = "green" if agent["status"] == "Package ready" else "blue"
        guide = agent["demo_guide"] or "Pending"
        rows.append(
            f"""
      <tr>
        <td><strong>{agent['agent_id']}</strong></td>
        <td>{agent['suite']}</td>
        <td>{agent['name']}</td>
        <td><span class="badge {ready_class}">{agent['status']}</span></td>
        <td>{agent['completed_phases']}/{agent['total_phases']}</td>
        <td>{'Ready' if agent['security_compliance_ready'] else 'Pending'}</td>
        <td><code>{guide}</code></td>
      </tr>"""
        )

    if not rows:
        rows.append("<tr><td colspan=\"7\">No Marketplace agent packages found.</td></tr>")

    summary = catalog["summary"]
    suites = ", ".join(summary["suites"]) if summary["suites"] else "None"
    return f"""
  <div class="card">
    <h2>Startup Marketplace AI Agents</h2>
    <p>Current OpenAI Oracle Fusion agent packages from the local Startup Marketplace directory.</p>
    <p>
      <span class="badge green">{summary['total_agents']} Agents</span>
      <span class="badge blue">{summary['package_ready']} Package Ready</span>
      <span class="badge blue">{summary['security_compliance_ready']} Security Reviewed</span>
      <span class="badge blue">Suites: {suites}</span>
    </p>
    <table width="100%">
      <tr>
        <th align="left">Agent</th>
        <th align="left">Suite</th>
        <th align="left">Name</th>
        <th align="left">Status</th>
        <th align="left">Phases</th>
        <th align="left">Security</th>
        <th align="left">Demo Guide</th>
      </tr>
      {''.join(rows)}
    </table>
    <p><a href="/v1/marketplace/agents">View Marketplace agent catalog JSON</a></p>
  </div>"""


# ── Pydantic Models ───────────────────────────────────────────────────────────

class ModuleInput(BaseModel):
    module: str
    record_count: int = 0
    data_volume_gb: float = 0.0
    customization_count: int = 0
    workflow_count: int = 0
    rice: dict[str, int] = Field(default_factory=dict)
    customizations: dict[str, int] = Field(default_factory=dict)

class AssessmentRequestBody(BaseModel):
    project_name: str
    customer_name: str
    source: str = Field(..., pattern="^(EBS|PEOPLESOFT)$")
    source_version: str
    modules: list[ModuleInput]
    metadata: dict[str, Any] = Field(default_factory=dict)

class MigrationProjectBody(BaseModel):
    project_name: str
    customer_name: str
    source: str
    source_version: str
    fusion_modules: list[str]
    go_live_target: str
    migration_method: str = "HYBRID"  # HYBRID | HDL_ONLY | FBDI_ONLY | REST_ONLY

class SourceFieldInput(BaseModel):
    name: str
    data_type: str = "STRING"
    nullable: bool = True
    description: str = ""

class FieldMappingRequestBody(BaseModel):
    project_name: str
    source: str = Field(..., pattern="^(EBS|PEOPLESOFT)$")
    module: str
    source_fields: list[SourceFieldInput]
    metadata: dict[str, Any] = Field(default_factory=dict)

class ArtifactPackageRequestBody(BaseModel):
    source_records: list[dict[str, Any]] = Field(default_factory=list)

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    source_systems: list[str]
    fusion_modules: list[str]
    services: dict[str, str]


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=__version__,
        timestamp=datetime.now(UTC).isoformat(),
        source_systems=SOURCE_SYSTEMS,
        fusion_modules=FUSION_MODULES,
        services={
            "AIAgentFactory":      os.getenv("AIAGENTFACTORY_URL", "http://localhost:8080"),
            "AISecurityEngine":    os.getenv("AISECURITYENGINE_URL", "http://localhost:8090"),
            "AIMemoryEngine":      os.getenv("AIMEMORYENGINE_URL", "http://localhost:8071"),
            "AIRulesEngineO":      os.getenv("AIRULESENGINEO_URL", "http://localhost:8050"),
            "AIOICEngine":         os.getenv("AIOICENGINE_URL", "http://localhost:8100"),
            "AIAIDPEngine":        os.getenv("AIAIDPENGINE_URL", "http://localhost:8110"),
            "AIOraclePlatformHub": os.getenv("AIORACLEPLATFORMHUB_URL", "http://localhost:8000"),
        },
    )


@app.get("/", response_class=HTMLResponse)
def console() -> str:
    """Migration Console UI."""
    return """<!DOCTYPE html>
<html>
<head>
  <title>AIFusionMigrationEngine Console</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 960px; margin: 40px auto; padding: 0 20px; background:#f5f5f5; }
    h1 { color: #cc0000; } h2 { color: #333; border-bottom: 2px solid #cc0000; padding-bottom: 6px; }
    .card { background:#fff; border-radius:8px; padding:20px; margin:16px 0; box-shadow:0 2px 6px rgba(0,0,0,.1); }
    .badge { display:inline-block; background:#cc0000; color:#fff; padding:3px 10px; border-radius:12px; font-size:.8em; margin:2px; }
    .badge.blue { background:#003366; } .badge.green { background:#267326; }
    pre { background:#f0f0f0; padding:12px; border-radius:6px; overflow-x:auto; font-size:.85em; }
    a { color:#cc0000; } button { background:#cc0000; color:#fff; border:none; padding:8px 18px; border-radius:4px; cursor:pointer; }
    code { font-size:.8em; color:#333; }
    table { border-collapse: collapse; } th, td { border-bottom:1px solid #e5e5e5; padding:8px 6px; vertical-align:top; }
  </style>
</head>
<body>
  <h1>🔄 AIFusionMigrationEngine</h1>
  <p>AI-powered Oracle EBS / PeopleSoft → Oracle Fusion Applications Migration Platform</p>

  <div class="card">
    <h2>Migration Paths</h2>
    <span class="badge">EBS → Fusion ERP</span>
    <span class="badge">EBS → Fusion HCM</span>
    <span class="badge">EBS → Fusion SCM</span>
    <span class="badge blue">PeopleSoft → Fusion HCM</span>
    <span class="badge blue">PeopleSoft → Fusion ERP</span>
    <span class="badge green">Fusion Administration</span>
  </div>

  <div class="card">
    <h2>Quick Links</h2>
    <a href="/docs">📄 API Docs (Swagger)</a> &nbsp;|&nbsp;
    <a href="/v1/catalog">📦 Module Catalog</a> &nbsp;|&nbsp;
    <a href="/v1/marketplace/agents">🤖 Marketplace Agents</a> &nbsp;|&nbsp;
    <a href="/v1/mappings/profiles">🧭 Mapping Profiles</a> &nbsp;|&nbsp;
    <a href="/v1/mappings">🗂️ Mapping Reports</a> &nbsp;|&nbsp;
    <a href="/v1/projects">📋 Migration Projects</a> &nbsp;|&nbsp;
    <a href="/health">❤️ Health Check</a>
  </div>

  """ + _marketplace_console_html() + """

  <div class="card">
    <h2>Run Assessment</h2>
    <pre>POST /v1/assess
{
  "project_name": "EBS R12.2 to Fusion Cloud",
  "customer_name": "Acme Corp",
  "source": "EBS",
  "source_version": "R12.2",
  "modules": [
    { "module": "GL", "record_count": 500000, "customization_count": 15 },
    { "module": "HRMS", "record_count": 25000, "customization_count": 80 }
  ]
}</pre>
  </div>

  <div class="card">
    <h2>Preview Field Mapping</h2>
    <pre>POST /v1/mappings/preview  // dry run
POST /v1/mappings          // save report
POST /v1/mappings/{mapping_id}/artifact-package
{
  "project_name": "EBS AP to Fusion Payables",
  "source": "EBS",
  "module": "AP",
  "source_fields": [
    { "name": "VENDOR_NUM" },
    { "name": "INVOICE_NUM" },
    { "name": "TERMS_NAME" },
    { "name": "XX_APPROVER_CODE" }
  ]
}</pre>
  </div>

  <div class="card">
    <h2>Shared Enterprise Services</h2>
    <table width="100%">
      <tr><th align="left">Service</th><th align="left">Port</th><th align="left">Usage</th></tr>
      <tr><td>AIAgentFactory</td><td>8080</td><td>Migration agent governance</td></tr>
      <tr><td>AISecurityEngine</td><td>8090</td><td>Data masking, audit, security</td></tr>
      <tr><td>AIMemoryEngine</td><td>8071</td><td>Project state, wave history</td></tr>
      <tr><td>AIRulesEngineO</td><td>8050</td><td>Validation and quality rules</td></tr>
      <tr><td>AIOICEngine</td><td>8100</td><td>OIC integrations, Fusion REST</td></tr>
      <tr><td>AIAIDPEngine</td><td>8110</td><td>FBDI/HDL data pipeline</td></tr>
      <tr><td>AIOraclePlatformHub</td><td>8000</td><td>Top-level orchestration</td></tr>
    </table>
  </div>
</body>
</html>"""


@app.get("/v1/marketplace/agents")
def marketplace_agents() -> dict[str, Any]:
    """Return local Startup Marketplace AI agent packages."""
    return _marketplace_catalog()


@app.get("/v1/catalog")
def module_catalog() -> dict:
    """Return the Fusion module migration catalog."""
    return {
        "ebs_modules": [
            {"id": "GL",   "name": "General Ledger",  "fusion_target": "ERP → GL",          "method": "FBDI"},
            {"id": "AP",   "name": "Payables",         "fusion_target": "ERP → Payables",    "method": "FBDI"},
            {"id": "AR",   "name": "Receivables",      "fusion_target": "ERP → Receivables", "method": "FBDI"},
            {"id": "FA",   "name": "Fixed Assets",     "fusion_target": "ERP → Fixed Assets","method": "FBDI"},
            {"id": "PO",   "name": "Purchasing",       "fusion_target": "SCM → Procurement", "method": "FBDI+REST"},
            {"id": "INV",  "name": "Inventory",        "fusion_target": "SCM → Inventory",   "method": "REST+FBDI"},
            {"id": "OM",   "name": "Order Management", "fusion_target": "SCM → OM",          "method": "REST"},
            {"id": "HRMS", "name": "HRMS",             "fusion_target": "HCM → Core HR",     "method": "HDL"},
            {"id": "PAY",  "name": "Payroll",          "fusion_target": "HCM → Payroll",     "method": "HDL+HSDL"},
            {"id": "PA",   "name": "Projects",         "fusion_target": "ERP → PPM",         "method": "REST+FBDI"},
        ],
        "peoplesoft_modules": [
            {"id": "CORE_HR",   "name": "Core HR",          "fusion_target": "HCM → Core HR",       "method": "HDL"},
            {"id": "PAYROLL",   "name": "Payroll",           "fusion_target": "HCM → Payroll",       "method": "HDL+HSDL"},
            {"id": "BENEFITS",  "name": "Benefits",          "fusion_target": "HCM → Benefits",      "method": "HDL"},
            {"id": "TIME_LABOR","name": "Time & Labor",      "fusion_target": "HCM → T&L",           "method": "HDL"},
            {"id": "TALENT",    "name": "Talent Management", "fusion_target": "HCM → Talent",        "method": "REST+HDL"},
            {"id": "GL",        "name": "General Ledger",    "fusion_target": "ERP → GL",            "method": "FBDI"},
            {"id": "AP",        "name": "Payables",          "fusion_target": "ERP → Payables",      "method": "FBDI"},
        ],
        "migration_methods": {
            "HDL":  "HCM Data Loader — bulk HCM data import via .dat files",
            "HSDL": "HCM Spreadsheet Data Loader — Excel-based HCM data loads",
            "FBDI": "File-Based Data Import — Excel workbook financial/SCM imports",
            "REST": "Fusion REST APIs — transactional and configuration data",
            "OIC":  "Oracle Integration Cloud — orchestrated integration migration",
        },
    }


@app.post("/v1/assess")
def run_assessment(body: AssessmentRequestBody) -> dict:
    """Run AI-powered source system assessment."""
    request = AssessmentRequest(
        project_name=body.project_name,
        customer_name=body.customer_name,
        source=body.source,
        source_version=body.source_version,
        modules=[m.model_dump() for m in body.modules],
        metadata=body.metadata,
    )
    try:
        report = _agent.run(request)
        return {
            "status": "completed",
            "report": {
                "project_name": report.project_name,
                "customer_name": report.customer_name,
                "summary": report.summary,
                "overall_complexity": report.overall_complexity,
                "overall_readiness": report.overall_readiness,
                "estimated_months": report.estimated_months,
                "recommended_waves": report.recommended_waves,
                "wave_plan": report.wave_plan,
                "module_details": report.module_details,
                "next_steps": report.next_steps,
                "model_route": report.model_route,
                "audit_event": report.audit_event,
            },
        }
    except ModelRoutePolicyError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/mappings/profiles")
def list_mapping_profiles() -> dict:
    """List supported source-to-Fusion field mapping profiles."""
    profiles = _mapping_engine.list_profiles()
    return {"profiles": profiles, "count": len(profiles)}


@app.post("/v1/mappings/preview")
def preview_field_mapping(body: FieldMappingRequestBody) -> dict:
    """Build a dry-run source-to-Fusion field mapping recommendation."""
    request = FieldMappingRequest(
        project_name=body.project_name,
        source=body.source,
        module=body.module,
        source_fields=[
            SourceField(
                name=field.name,
                data_type=field.data_type,
                nullable=field.nullable,
                description=field.description,
            )
            for field in body.source_fields
        ],
        metadata=body.metadata,
    )
    try:
        report = _mapping_engine.build_mapping(request)
        return {"status": "completed", "report": report.to_dict()}
    except ModelRoutePolicyError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/v1/mappings")
def create_field_mapping(body: FieldMappingRequestBody) -> dict:
    """Build and persist a source-to-Fusion field mapping recommendation."""
    request = FieldMappingRequest(
        project_name=body.project_name,
        source=body.source,
        module=body.module,
        source_fields=[
            SourceField(
                name=field.name,
                data_type=field.data_type,
                nullable=field.nullable,
                description=field.description,
            )
            for field in body.source_fields
        ],
        metadata=body.metadata,
    )
    try:
        report = _mapping_engine.build_mapping(request)
        saved = _mapping_repository.save(report)
        return {"status": "created", "report": saved}
    except ModelRoutePolicyError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/mappings")
def list_field_mappings() -> dict:
    """List persisted field mapping reports."""
    mappings = _mapping_repository.list_reports()
    return {"mappings": mappings, "count": len(mappings)}


@app.get("/v1/mappings/{mapping_id}")
def get_field_mapping(mapping_id: str) -> dict:
    """Retrieve a persisted field mapping report."""
    try:
        report = _mapping_repository.get(mapping_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if report is None:
        raise HTTPException(status_code=404, detail="Mapping report not found.")
    return {"report": report}


@app.post("/v1/mappings/{mapping_id}/artifact-package")
def create_mapping_artifact_package(
    mapping_id: str,
    body: ArtifactPackageRequestBody,
) -> dict:
    """Generate starter migration artifacts from a persisted mapping report."""
    try:
        report = _mapping_repository.get(mapping_id)
        if report is None:
            raise HTTPException(status_code=404, detail="Mapping report not found.")
        package = _artifact_package_builder.build_package(
            report,
            source_records=body.source_records,
        )
        return {"status": "created", "package": package.to_dict()}
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/v1/migration-packages/{package_id}/validate")
def validate_migration_package(package_id: str) -> dict:
    """Validate generated starter migration package files and manifest."""
    try:
        report = _package_validator.validate(package_id)
        return {"status": report.status, "validation": report.to_dict()}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/v1/projects")
def list_projects() -> dict:
    """List all migration projects from registry."""
    artifacts = Path(__file__).parent.parent / "artifacts" / "assessments"
    projects = []
    if artifacts.exists():
        for f in sorted(artifacts.glob("*.json")):
            try:
                data = json.loads(f.read_text())
                projects.append({
                    "project_name": data.get("project_name"),
                    "customer_name": data.get("customer_name"),
                    "source": data.get("source"),
                    "assessment_date": data.get("assessment_date"),
                    "overall_readiness": data.get("overall_readiness"),
                    "estimated_months": data.get("estimated_months"),
                    "recommended_waves": data.get("recommended_waves"),
                })
            except Exception:
                pass
    return {"projects": projects, "count": len(projects)}
