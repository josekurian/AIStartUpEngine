# Traces and Observability

Purpose: define what must be observable before any agent workflow moves from prototype to pilot.

## Required Trace Fields

- Agent or assistant name.
- Workflow ID.
- User/request ID where permitted.
- Customer/tenant ID where permitted.
- Tool calls requested.
- Tool calls approved.
- Tool calls denied.
- Human approval ID when applicable.
- Source documents used.
- Model/provider route.
- Structured output validation status.
- Eval result or acceptance check.
- Error, retry, and fallback notes.

## Promotion Rule

No workflow can move from demo to pilot until trace output proves:

- the hub boundary was used,
- source retrieval was auditable,
- high-risk actions required approval,
- unsafe requests were blocked or escalated,
- eval results were recorded.

