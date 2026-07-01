# OpenAI Architecture Standards

Source of truth: `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`.

## Architecture Boundary

- `OpenAIFrontierOracleAgentArchitecture` owns OpenAI-facing standards, schemas, agent specs, evals, traces, and guardrails.
- `AIOraclePlatformHub` is the mandatory execution boundary for high-risk or customer-facing actions.
- Existing engines remain the implementation backbone: `AIAgentFactory`, `AISecurityEngine`, `AIRulesEngineO`, `AIMemoryEngine`, `AIOICEngine`, `AIAIDPEngine`, and `AIFusionMigrationEngine`.
- Custom GPTs, ChatGPT Apps, and Workspace Agents are front doors and operator copilots. They must not become production transaction engines.
- Demo mode and production mode must be separate at the endpoint, data, logging, approval, and deployment levels.

## Surface Selection

| Need | Standard surface |
| --- | --- |
| Stateful, multimodal, tool-using workflow | Responses API |
| Multi-agent orchestration, handoffs, tracing, state, or human review | Agents SDK |
| Custom GPT calling approved Hub APIs | GPT Actions with OpenAPI schemas |
| ChatGPT App, private data source, shared tool boundary, or API-accessible connector | MCP |
| Guided discovery, demo operation, assessment intake, sales support | Custom GPT or Assistant |
| Live Oracle/Fusion/OIC execution | Hub-routed backend workflow only |

## Responses API Standards

- Use Responses API for new API-backed agent workflows that need tools, structured outputs, file search, web search, MCP, reasoning summaries, or state chaining.
- Pass stable system/developer guidance in `instructions`; pass user or workflow input in `input`.
- Use `previous_response_id` or approved conversation state storage only when retention, tenant isolation, and audit requirements are satisfied.
- Set `store: false` for sensitive, regulated, or unapproved customer data unless an approved retention policy requires storage.
- Use hosted tools only when their data path is approved. Use custom function tools for HybridGenAI and Oracle workflow actions.
- Disable parallel tool calls for tools with ordering dependencies, shared mutable state, or approval-sensitive side effects.
- Every tool-using response must produce a traceable run identifier that can be linked to Hub workflow state and audit events.

## Agents SDK Standards

- Use Agents SDK when the workflow needs code-first orchestration, handoffs, guardrails, tracing, resumable state, sandbox execution, or human approval.
- Define every agent with: mission, allowed inputs, output contract, tools, refusal conditions, escalation path, approval class, eval set, and fallback behavior.
- Define every agent harness with model, storage, encoding/retrieval, memory, semantic, agent loop, and context engineering layers. See `docs/Agent_Harness_Standard.md`.
- Use a specialist agent as a tool when the manager must remain responsible for the final answer.
- Use handoff only when the specialist should own the next step and the handoff criteria are explicit.
- Keep business rules and approval thresholds in `AIRulesEngineO` or `AISecurityEngine`, not only in agent instructions.
- Wrap important workflow segments in trace spans: intake, retrieval, policy check, tool call, approval, execution, and final response.
- Production SDK workflows must support pause/resume around human approvals and failed tool calls.

## GPT Actions Standards

- GPT Actions may call only approved `AIOraclePlatformHub` endpoints or demo/assessment endpoints explicitly marked safe.
- Every GPT Action requires an OpenAPI schema with clear operation IDs, concise descriptions, JSON input/output, auth requirements, and error responses.
- Action instructions must reference exact action names and required parameters from the OpenAPI schema.
- GPT Actions must not expose direct Oracle credentials, OIC execution credentials, database credentials, or customer secrets.
- Write, financial, HR, healthcare, legal, security, production, and external-message actions must return an approval request or draft, not execute directly.
- Schemas must omit endpoints the GPT should not use.

## MCP Standards

- Use MCP for ChatGPT Apps, private knowledge/data integrations, reusable tool boundaries, and API integrations that need a standard protocol.
- Data-only MCP servers should expose narrow read tools such as `search` and `fetch` with structured outputs and canonical URLs for citations.
- Tool-enabled MCP servers must classify each tool as read-only, draft-only, approval-required, or prohibited.
- MCP tools must not request broad conversation summaries, personal data, secrets, or unrelated parameters.
- Remote MCP servers require explicit trust review, authentication design, tenant isolation, and prompt-injection testing before workspace use.
- Write-capable MCP tools must route through Hub approval and audit controls.

## Custom GPT And Assistant Boundaries

- Use Custom GPTs for discovery, demo guidance, assessment intake, internal command-center flows, and cited read-only analysis.
- Treat each Custom GPT or assistant as `model + harness`; reasoning is supplied by the model, while memory, tools, retrieval, perception, context control, approvals, evals, and traces are owned harness surfaces.
- Do not put secrets, customer credentials, regulated data, or hidden production procedures in GPT instructions.
- Do not rely on Custom GPT instructions as the only safety layer for production workflows.
- Custom GPTs may collect inputs, call approved read-only or draft-producing actions, explain outputs, and hand off to Hub workflows.
- Custom GPTs must disclose demo/synthetic-data mode when presenting demo results.
- Customer-specific outputs require human approval before external sharing.

## Tool Description Standards

Each tool description must include:

- What the tool does.
- When to use it and when not to use it.
- Required inputs and validation rules.
- Output shape and important fields.
- Side effects and downstream systems touched.
- Idempotency and retry safety.
- Approval requirement and risk class.
- Common error modes and fallback behavior.
- Data classification limits.

Tool names must be specific action verbs, such as `search_policy_documents`, `draft_supplier_payment_exception`, or `create_prior_auth_review_packet`.

## Structured Output Standards

- Use structured outputs for business artifacts, action plans, approval requests, eval results, risk assessments, extraction results, and workflow status.
- Schemas must set required fields, enums for status/risk values, and `additionalProperties: false` unless extensibility is explicitly needed.
- Include `schema_version`, `source_ids`, `confidence`, `missing_information`, and `requires_human_review` where decisions depend on evidence.
- RAG outputs must include source citations or `missing_source_reason`.
- Approval outputs must include approver role, action summary, risk class, evidence, expiration, and requested decision.
- Never parse critical business artifacts from free-form prose when a schema can be used.

## Tracing And Observability

- Trace every production agent run and every demo intended for customer presentation.
- Traces must capture model calls, tool calls, tool outputs or safe summaries, handoffs, guardrail results, approval events, and custom spans.
- Sensitive payloads must be redacted or summarized according to data policy before trace export.
- Hub workflow IDs, tenant IDs, user IDs, approval IDs, and tool-call IDs must be correlatable.
- Failed, refused, interrupted, and approval-denied runs must be traceable.
- Use traces first for debugging, then promote representative traces into eval datasets.

## Eval Standards

- No agent, GPT Action, MCP server, or tool contract is production-ready without an eval set.
- Minimum evals must cover happy path, missing data, ambiguous authorization, prompt injection, unsafe execution request, wrong-tool selection, tool failure, and approval-required paths.
- RAG evals must test retrieval quality, citation accuracy, source filtering, and refusal when evidence is missing.
- Workflow evals must verify tool choice, handoff choice, approval routing, structured output validity, and audit event completeness.
- Release gates require passing evals, reviewed traces, and documented residual risks.

## Human Approval Standards

- Human approval is mandatory for financial, HR, healthcare, legal, security, production-change, customer-communication, and live Oracle transaction actions.
- Approval must occur before side effects, not after execution.
- Approval requests must present a concise action summary, evidence, risk class, affected systems, rollback option, and exact payload to be submitted.
- Approval decisions must be logged with approver identity, timestamp, decision, rationale, and resulting action.
- Agents may draft and recommend; they may not self-approve high-risk actions.

## Project-Start Checklist

- Architecture gate approved.
- Data/security gate approved.
- Agent mission, tools, inputs, outputs, constraints, and approval gates documented.
- OpenAPI or MCP boundary selected for each front door.
- Structured output schemas defined for business artifacts.
- Trace and eval plan created.
- Demo mode and production mode separated.
- Human approval policy mapped to tool risk classes.
