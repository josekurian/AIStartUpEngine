# Custom GPT and Assistant Strategy

Status: initial implementation draft  
Source: `BusinessPlan/OpenAI_Frontier_Oracle_Agent_Updated_Implementation_Plan.md`

## Strategy

Use Custom GPTs and assistants as controlled front-door experiences. Do not use them as production execution engines.

Custom GPTs may:

- Guide discovery.
- Collect structured inputs.
- Explain demos.
- Query approved read-only knowledge.
- Call approved GPT Actions through OpenAPI schemas.
- Prepare drafts and approval packets.

Custom GPTs must not:

- Store customer secrets in instructions.
- Execute live Oracle transactions directly.
- Bypass `AIOraclePlatformHub`.
- Use customer data without an approved data-handling path.
- Share external claims or commitments without human approval.

## Initial Assistant Portfolio

| Assistant | Purpose | Action mode | First artifact |
| --- | --- | --- | --- |
| Oracle Agent Factory GPT | Recommend agent candidates and readiness backlog | read-only hub actions | `Oracle_Agent_Factory_GPT.md` |
| Oracle Finance Demo GPT | Guide finance demo execution | demo-only synthetic actions | `Oracle_Finance_Demo_GPT.md` |
| Healthcare AI Assessment GPT | Collect prior authorization workflow details | assessment/demo actions only | `Healthcare_AI_Assessment_GPT.md` |
| Enterprise RAG Analyst GPT | Query approved knowledge collections | source-filtered RAG/MCP | `Enterprise_RAG_Analyst_GPT.md` |
| Fusion Migration Discovery GPT | Collect EBS/PeopleSoft migration discovery facts | assessment actions only | `Fusion_Migration_Discovery_GPT.md` |
| Security Review GPT | Draft security questionnaire responses | read-only evidence resources | `Security_Review_GPT.md` |

## Assistant Instruction Standard

Each assistant file should include:

- Name and mission.
- Agent Harness Profile with model, storage, encoding/retrieval, memory, semantic, agent loop, and context engineering layers.
- Allowed users and use cases.
- Data classification rules.
- Available actions and required parameters.
- Refusal/escalation conditions.
- Human approval requirements.
- Output format.
- Demo vs production restrictions.
- Test prompts and expected behavior.

## Shared Agent Harness Standard

Every assistant follows `docs/Agent_Harness_Standard.md`.

Harness principle:

```text
agent = model + harness
```

The model supplies reasoning. The harness supplies memory boundaries, storage, retrieval, semantic schemas, tool use, perception inputs, context engineering, approvals, evals, and trace/audit evidence. A model can be swapped only when the harness contract remains stable and local evals still pass.
