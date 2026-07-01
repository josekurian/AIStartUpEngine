"""
AIFusionMigrationEngine
=======================
AI-powered Oracle EBS and PeopleSoft to Oracle Fusion Applications migration platform.

Consumes:
- AIAgentFactory    — migration agent creation and governance
- AISecurityEngine  — data security, audit, masking
- AIMemoryEngine    — migration project state and history
- AIRulesEngineO    — data quality and compliance validation rules
- AIOICEngine       — OIC integrations and Fusion REST APIs
- AIAIDPEngine      — FBDI/HDL data pipeline
- AIOraclePlatformHub — top-level orchestration hub

Migration paths:
- Oracle EBS (11i / R12.1 / R12.2) → Oracle Fusion Cloud
- PeopleSoft (8.9 / 9.1 / 9.2) → Oracle Fusion Cloud
- Oracle Fusion Applications Administration
"""

__version__ = "1.0.0"
__author__  = "HybridGenAI"

SOURCE_SYSTEMS = ["EBS", "PEOPLESOFT"]
FUSION_MODULES = ["HCM", "ERP", "SCM", "EPM", "CX"]
MIGRATION_METHODS = ["HDL", "FBDI", "HSDL", "REST", "OIC"]
DEFAULT_PORT = 8120
