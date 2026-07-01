# AIStartUpEngine

This workspace is configured for the Hybrid Cloud Services LLC / HybridGenAI startup plan focused on AI automation services for Oracle customers.

Primary plan:

- `BusinessPlan/Oracle_AI_Automation_Startup_Implementation_Plan.md`
- `BusinessPlan/Technical_Asset_Inventory_And_Integration_Strategy.md`
- `BusinessPlan/Oracle_Startup_Business_Ideas_Expansion_Plan.md`
- `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`
- `Operations/Startup_Execution_Checklist.md`

Directory map:

- `BusinessPlan/`: startup strategy, offers, roadmap, budget, milestones.
- `Architecture/`: solution architecture, Oracle integration patterns, technical designs.
- `Sales/`: customer discovery, outreach, proposals, pricing, ROI materials.
- `Operations/`: delivery process, onboarding, support, internal operating model.
- `Operations/WorkspaceAgents/`: AI automated startup agent operating model, registry, and rollout backlog.
- `Operations/Workflows/`: human-in-the-loop AI workflow runbooks and machine-readable workflow catalog.
- `Operations/Templates/`: approval and agent-output templates.
- `Operations/OptimizationTuning/`: required optimization and tuning playbooks for AI Agents, AI Workflows, Sub-Agents, AI assistants, prompts, tools, retrieval, evals, cost, performance, reliability, security, and governance.
- `.env.example`: sample environment variables for AI automation, model providers, connectors, hub/engine URLs, approval gates, and shared services.
- `.env`: local non-secret defaults that route eligible internal model work to Ollama first.
- `Security/`: security overview, data protection, AI governance, compliance readiness.
- `PartnerProgram/`: Oracle, OpenAI, NVIDIA, and cloud partner materials.
- `ProductRoadmap/`: future HybridGenAI platform modules and SaaS transition.
- `Docs/`: source documents reviewed for this plan.

Recommended next build item:

- Oracle Finance Agent demo using `/Users/josekurian/AIOraclePlatformHub` as the control plane and the companion engines as reusable platform modules.

Phase 0/1 ready assets:

- `Sales/Website_Copy.md`: website and landing-page copy.
- `Sales/Capability_Deck_Outline.md`: customer meeting deck outline.
- `Sales/Oracle_AI_Agent_Solution_Brief.md`: Oracle AI Agent Accelerator one-page brief.
- `Sales/Oracle_AI_Automation_Assessment.md`: discovery and paid assessment structure.
- `Sales/AI_Automation_ROI_Calculator.md`: ROI model and qualification thresholds.
- `Architecture/Oracle_Finance_Agent_Demo_Spec.md`: first demo scope and acceptance criteria.
- `Security/AI_Security_And_Governance_Baseline.md`: minimum enterprise controls.
- `Operations/WorkspaceAgents/AI_Automated_Startup_Agent_Operating_Model.md`: workspace agent registry and human approval rules.
- `Operations/Workflows/Startup_AI_Workflows.md`: startup workflows for email drafting, web research, market research, outreach, discovery, proposals, demos, security, partners, content, and roadmap.
- `Operations/Workflows/AI_Workflow_Catalog.yaml`: structured workflow catalog for future automation/orchestration.
- `Operations/Templates/Human_Approval_Record.md`: required approval record for external or high-risk actions.
- `Operations/Templates/Agent_Output_Template.md`: standard output format for workspace agents.
- `Operations/SharedServices/AI_Automation_Environment_And_Shared_Services.md`: shared service configuration and agent optimization policy.
- `Operations/OptimizationTuning/Optimization_Runbook.md`: required process for using optimization and tuning playbooks when adding or improving agents, workflows, sub-agents, assistants, prompts, tools, retrieval, evals, model routing, security, cost, or performance.

Local model cost controls:

| Purpose | Model |
| --- | --- |
| Extraction, code, reasoning | `phi4:14b` |
| Summarization | `llama3.1:latest` |
| Classification and routing | `llama3.2:3b` |
| Embeddings | `nomic-embed-text` |

Use paid hosted models only for approved customer-facing work, hosted tools, web/file search, large-context work, or cases where evals show local quality is not sufficient.

Additional reusable assets:

- `/Users/josekurian/FrontierTemplate`: Oracle enterprise demo pack and sales collateral.
- `/Users/josekurian/EnterpriseTemplate`: production-ready customer deployment template.
- `/Users/josekurian/AIAgents`: broad internal agent/workflow/MCP source library.
- `/Users/josekurian/EnterpriseAIAutomation`: Oracle/OpenAI knowledge base, OCI deployment, orchestrator, and partner material.
