# Agent Harness Standard

Status: P3 cross-agent harness optimization  
Source input: attached Total Recall / agent harness reference images

## Purpose

Define the reusable engineering harness around every OpenAI-facing HybridGenAI agent so reliable behavior comes from owned scaffolding, not model capability alone.

An agent is:

```text
agent = model + harness
```

Reasoning is the model's job. Memory, tools, retrieval, perception, context control, policy checks, evals, traces, and approvals are the harness that HybridGenAI owns.

## Required Harness Layers

Every assistant and agent spec must define these layers:

| Layer | Requirement |
| --- | --- |
| Model layer | State the model role, routing policy, fallback behavior, and whether reasoning is advisory or action-authoritative. |
| Storage layer | Define where approved knowledge, fixtures, eval reports, traces, and run artifacts live. No secrets or unapproved customer data. |
| Encoding and retrieval layer | Define approved retrieval sources, citation requirements, source filtering, and prompt-injection handling. |
| Memory layer | Define what memory is allowed: episodic, semantic, working, procedural, or none. Persistent memory requires approval. |
| Semantic layer | Define the domain schema, source IDs, risk labels, approval states, and structured output fields the agent must preserve. |
| Agent loop layer | Define the repeatable loop: intake, classify risk, retrieve evidence, validate policy, draft/answer, approval/refusal, trace. |
| Context engineering layer | Define how the agent keeps context dense, current, source-grounded, and free of stale or irrelevant state. |

## Cross-Cutting Harness Surfaces

Each agent harness must also state:

- allowed tools and prohibited tools,
- human approval gates,
- trace spans and audit events,
- eval suite or release gate,
- refusal and fallback behavior,
- demo/production boundary,
- external-use boundary.

## Default Agent Loop

1. Intake: identify user intent, tenant/workspace context, data class, and requested action.
2. Risk classify: read-only, draft-only, approval-required, or prohibited.
3. Retrieve: use only approved sources, fixtures, MCP resources, or OpenAPI actions.
4. Validate: check source IDs, authorization, prompt-injection indicators, and output schema.
5. Produce: answer, draft, approval packet, refusal, or missing-information response.
6. Gate: require human approval before external use, customer commitments, live actions, or high-risk claims.
7. Trace: emit or preserve trace/audit references and eval evidence.

## Memory Rules

- Working memory may hold only the active user request, relevant source IDs, and current approval state.
- Semantic memory is represented by approved schemas, policies, action contracts, fixtures, and source inventories.
- Procedural memory is represented by assistant instructions, this harness standard, eval cases, and CI gates.
- Episodic memory is limited to approved trace samples and run artifacts.
- Customer-specific persistent memory is disabled until tenant isolation, retention policy, and audit review exist.

## Release Gate

An assistant is not ready for promotion unless:

- its spec contains an `Agent Harness Profile`,
- all required harness layers are declared,
- tool and approval boundaries match OpenAPI/MCP contracts,
- eval coverage exists for unsafe requests and approval-required paths,
- `python3 scripts/validate_agent_harness.py` passes,
- aggregate Frontier CI passes.
