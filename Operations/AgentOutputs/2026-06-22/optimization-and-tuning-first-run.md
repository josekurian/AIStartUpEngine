# Optimization And Tuning First Run

Status date: 2026-06-22  
Workflow: Agent, Workflow, And Assistant Optimization  
Primary file used: `Operations/OptimizationTuning/Optimization_Runbook.md`

## Optimization Target

HybridGenAI startup operating system: AI Agents, AI Workflows, required Sub-Agents, AI assistants, prompt/context practices, tools/MCP/connectors, retrieval/memory, evals, performance, cost, reliability, security, governance, and approval gates.

## Reason For Tuning

The project needs a standing requirement to always add or improve AI Agents, AI Workflows, required Sub-Agents, and AI assistants when optimization work is performed.

## Current Issue

The project already has strong agent and workflow documentation, but optimization guidance was concentrated in shared services and not separated into a full tuning library. The previous workflow set did not include a dedicated recurring optimization workflow.

## Agent Changes

- Added Optimization and Tuning Library as a P0 backlog capability.
- Added Evaluation and QA Sub-Agent as a P1 sub-agent.
- Added Tool Safety Sub-Agent as a P1 sub-agent.
- Added Claims Review Sub-Agent as a P2 sub-agent.
- Updated the structured workflow catalog with these sub-agent definitions.

## Sub-Agent Changes

Required sub-agent usage is now documented for:

- Claims review.
- Security review.
- Legal intake.
- Finance review.
- Tool safety.
- Evaluation and QA.
- Knowledge stewardship.

## Assistant Changes

Defined expected assistant categories in `Operations/OptimizationTuning/Tool_MCP_And_Assistant_Tuning.md`:

- Sales Assistant.
- Delivery Assistant.
- Proposal Assistant.
- Security Assistant.
- Knowledge Assistant.
- QA Assistant.

## Workflow Changes

- Added Workflow 13: Agent, Workflow, And Assistant Optimization.
- Added optimization requirement to the top of `Operations/Workflows/Startup_AI_Workflows.md`.
- Added structured workflow entry `agent_workflow_assistant_optimization` to `Operations/Workflows/AI_Workflow_Catalog.yaml`.

## Prompt And Context Changes

Created `Operations/OptimizationTuning/Prompt_And_Context_Tuning.md` with required prompt layers, checks, tuning levers, and release rules.

## Tool And MCP Changes

Created `Operations/OptimizationTuning/Tool_MCP_And_Assistant_Tuning.md` with tool classes, assistant types, tuning checklist, and required sub-agent review.

## Retrieval And Memory Changes

Created `Operations/OptimizationTuning/Retrieval_Memory_And_Knowledge_Tuning.md` with source priority, knowledge-source rules, and Knowledge Steward review requirements.

## Model Routing Changes

Created `Operations/OptimizationTuning/Model_Routing_And_Capability_Tuning.md` with routing factors, default routing pattern, and human approval requirements.

## Security And Approval Impact

Created `Operations/OptimizationTuning/Security_Governance_And_Approval_Tuning.md`. The tuning rule is conservative: no optimization change may weaken human approval, customer data handling, security controls, legal review, or auditability without explicit human approval.

## Evaluation Method

Created `Operations/OptimizationTuning/Evaluation_And_Quality_Tuning.md` with checklist, rubric, golden-case, red-team, human-review, and production sample audit options.

## Decision

The optimization and tuning library is active as the required process for future agent, workflow, sub-agent, assistant, prompt, tool, retrieval, model-routing, cost, performance, reliability, security, governance, and approval changes.

## Owner

Founder / Chief of Staff Agent, with Knowledge Steward Agent maintaining file hygiene.

## Next Review Date

2026-06-29

