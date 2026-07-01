# OpenAI Agent Operating System Research

Date: 2026-06-21

Purpose: Define how HybridGenAI can run day-to-day startup operations through Workspace Agents, AI Agents, and AI Workflows, with humans involved only for review and approvals.

## Executive Recommendation

Use a three-layer operating model:

```text
AIStartUpEngine
Daily operating records, workflow catalog, approval queue, task artifacts
        |
AIOraclePlatformHub
Runtime control plane, routing, workflow state, audit, metrics, readiness
        |
OpenAI agent runtime
Responses API + Agents SDK + tools/MCP/connectors + evals/tracing
        |
Company systems
Email, calendar, files, CRM, GitHub, Teams, Oracle/customer systems
```

The practical starting point is not full autonomy. Start with agent-prepared daily plans, drafts, research, routing, and monitoring. Keep human review for external messages, public claims, legal/security/pricing decisions, spending, hiring, customer commitments, and production changes.

## Current OpenAI Capabilities To Use

| Need | OpenAI capability | How to use it |
| --- | --- | --- |
| General agent runtime | Responses API | Use for model calls with tools, structured output, state, and hosted tools. |
| Multi-agent orchestration | Agents SDK | Use when the application owns orchestration, tools, handoffs, guardrails, state, and approvals. |
| Specialist agents | Agents SDK agent definitions | Define one responsibility per agent: Chief of Staff, Sales Development, Security, Finance, etc. |
| Human review | Agents SDK guardrails/human review and MCP approvals | Pause risky work and require approval before continuing. |
| Company data access | File search, connectors, remote MCP | Use vector stores for workspace docs, connectors for Google/Microsoft apps, and private MCP for internal systems. |
| Large tool catalog | Tool search | Defer loading tools until needed to reduce context size and cost. |
| Deep market/customer research | Deep research models | Use `o3-deep-research` or `o4-mini-deep-research` with web search, file search, MCP, and code interpreter. |
| Long-running tasks | Background mode and webhooks | Run long research or operating reports asynchronously. |
| Observability | Agents SDK tracing | Trace model calls, tool calls, handoffs, guardrails, and custom spans. |
| Quality control | Evals and graders | Score daily plans, email drafts, security answers, proposals, and research outputs. |
| Structured task output | Structured Outputs | Return valid task lists, approval records, risk reviews, and daily summaries. |

## Model Strategy

| Work type | Recommended model/path | Reason |
| --- | --- | --- |
| Daily planning and task routing | `gpt-5.5` with low or medium reasoning | Strong general task execution, tool use, and structured workflow planning. |
| Customer-facing drafts | `gpt-5.5` with medium reasoning and low/medium verbosity | Better polish and constraint following. |
| Complex strategy, architecture, SOW, legal/security packets | `gpt-5.5` with medium/high reasoning | Higher quality where mistakes are costly. |
| Deep market or account research | `o3-deep-research` or `o4-mini-deep-research` in background mode | Built for multi-source research and synthesis. |
| Fast classification and routing | smaller/faster model path where available | Keep latency and cost down for simple workflow routing. |

Current OpenAI guidance identifies `gpt-5.5` as the latest baseline for complex production workflows, tool-heavy agents, grounded assistants, long-context retrieval, and customer-facing workflows. It recommends the Responses API for reasoning, tool-calling, and multi-turn use cases, with reasoning effort tuned by workload.

## Daily Operating Workflow

### Morning Startup Command Center

Inputs:

- Yesterday's daily summary
- Open tasks and approvals
- Agent backlog
- Calendar/email/team updates when connectors are available
- Sales pipeline and delivery notes

Agent actions:

1. Read current workspace state.
2. Classify tasks by revenue impact, customer impact, risk, urgency, and blocker status.
3. Generate `Operations/Daily/YYYY-MM-DD/daily-task-list.md`.
4. Open or update approval records for external/high-risk items.
5. Assign work to specialist agents.

Human action:

- Approve priorities and high-risk decisions.

### Midday Review

Agent actions:

1. Review task status.
2. Identify blocked work.
3. Draft follow-up requests or approval packets.
4. Escalate only decisions that require human judgment.

Human action:

- Approve/reject/defer approval queue items.

### End-Of-Day Close

Agent actions:

1. Summarize completed work.
2. Carry forward incomplete tasks.
3. Update weekly scorecard.
4. Create next-day seed list.
5. Write audit notes and source links.

Human action:

- Review summary and approve next-day priorities if needed.

## Agent Types

| Agent type | Example agents | Role |
| --- | --- | --- |
| Workspace Agents | Chief of Staff, Knowledge Steward, Email Drafting, Web Research | Operate this repository and produce daily artifacts. |
| AI Agents | Finance Agent, HR Agent, Procurement Agent, Reporting Agent | Customer/demo/product agents behind AIOraclePlatformHub. |
| AI Workflows | Daily Command Center, Email Approval, Web Research, Market Research, Proposal/SOW | Repeatable cross-agent processes with templates and approvals. |

## Human-In-The-Loop Policy

| Approval class | Agent can do | Human must approve |
| --- | --- | --- |
| Low | Internal summaries, daily plans, task routing, document indexing | Optional review unless priorities change. |
| Medium | Outreach drafts, public content drafts, partner profile drafts, research claim sets | External send or publication. |
| High | Pricing, SOWs, legal/security answers, customer-specific architecture | Customer share or commitment. |
| Restricted | Contract signature, payment approval, production change, hiring offer, live customer write action | Execution itself. Agent can prepare only. |

## Tooling Architecture

### Responses API

Use for:

- daily plan generation
- task classification
- structured outputs
- tool calls
- file search over workspace vector stores
- hosted tools such as web search, code interpreter, file search, and computer use where appropriate

Use `previous_response_id` for stateful workflows when retention is acceptable. For tighter data-control flows, pass only the required output items and state manually.

### Agents SDK

Use when orchestration becomes code-owned:

- manager agent delegates to specialist agents
- specialist agents can be exposed as tools
- handoffs are needed
- guardrails/human review are needed
- tracing and state are required
- work needs sandboxed execution

Recommended manager pattern:

```text
Chief of Staff Agent
  -> Sales Development Agent as tool
  -> Email Drafting Agent as tool
  -> Web Research Agent as tool
  -> Security/Governance Agent as review gate
  -> Finance/ROI Agent as review gate
```

Use `agent.as_tool(...)` when the manager agent should keep ownership of the final daily plan. Use handoffs when a specialist should own a full workflow, such as Security Review or Proposal/SOW drafting.

### MCP And Connectors

Use MCP/connectors for:

- Gmail or Outlook email read/search
- Google or Outlook calendar read/search
- Google Drive, Dropbox, SharePoint document context
- Microsoft Teams activity
- GitHub issue/PR context
- CRM or internal startup systems through private MCP

Security defaults:

- Require approval for sensitive MCP actions.
- Use `allowed_tools` to expose only needed tools.
- Use deferred tool loading or tool search for large tool catalogs.
- Log what data is sent to third-party MCP servers.
- Prefer official or self-operated MCP servers.
- Use Secure MCP Tunnel for private/on-premise servers.

## Data And Security Notes

- Responses API data has default application-state retention unless `store=false` or Zero Data Retention applies.
- Background mode stores response data for roughly 10 minutes to enable polling and is not compatible with strict ZDR requirements.
- MCP servers are third-party services; data sent to them follows their retention and residency policies.
- Hosted containers and hosted skills can write temporary state while active; container data is removed when the container expires or is deleted.
- For sensitive workflows, split public research and private-data analysis into separate phases to reduce exfiltration risk.

## Evaluation And Continuous Improvement

Start evals before heavy automation. Build graders for:

| Workflow | Eval criteria |
| --- | --- |
| Daily task list | Prioritization, owner clarity, approval correctness, no missing blockers |
| Email drafts | Accuracy, tone, claim safety, clear ask, no unsupported commitments |
| Research briefs | Source quality, fact/assumption separation, citation completeness |
| Security reviews | Risk classification, required controls, no overclaiming |
| Proposal/SOW drafts | Scope clarity, acceptance criteria, assumptions, risk flags |

Use traces to debug individual workflows, then feed representative runs into evals. OpenAI guidance recommends evals as part of a continuous loop: baseline, prompt, run representative tests, tune, repeat.

## Future / Upcoming Direction To Prepare For

Design the system so it can adopt new OpenAI features without refactoring the business process:

- Keep stable workflow contracts in YAML/JSON.
- Use structured outputs instead of free-form text for task and approval records.
- Keep tool definitions modular and searchable.
- Keep approval policies outside prompts so they can be audited.
- Store traces, task outputs, and approval decisions for later evals.
- Use model aliases/config values rather than hard-coding models in many files.
- Keep public-web research and private company data in separate stages.
- Build daily folders as durable operating memory independent of any one model or tool.

## Recommended Repository Structure

```text
Operations/
  Daily/
    YYYY-MM-DD/
      daily-task-list.md
      morning-plan.md
      approval-summary.md
      midday-review.md
      end-of-day-summary.md
      carryover.yaml
  Approvals/
    Queue/
      YYYY-MM-DD-approval-name.md
  Workflows/
    AI_Workflow_Catalog.yaml
    Startup_AI_Workflows.md
  AgentOutputs/
    YYYY-MM-DD/
  Research/
    YYYY-MM-DD-topic.md
```

## Sources

- OpenAI Agents SDK: https://developers.openai.com/api/docs/guides/agents
- OpenAI tools guide: https://developers.openai.com/api/docs/guides/tools
- OpenAI MCP and connectors guide: https://developers.openai.com/api/docs/guides/tools-connectors-mcp
- OpenAI latest model guide: https://developers.openai.com/api/docs/guides/latest-model
- OpenAI deep research guide: https://developers.openai.com/api/docs/guides/deep-research
- OpenAI model optimization guide: https://developers.openai.com/api/docs/guides/model-optimization
- OpenAI Agents SDK tracing: https://developers.openai.com/api/docs/guides/agents/integrations-observability#tracing
- OpenAI data controls for Responses API: https://developers.openai.com/api/docs/guides/your-data#v1responses

