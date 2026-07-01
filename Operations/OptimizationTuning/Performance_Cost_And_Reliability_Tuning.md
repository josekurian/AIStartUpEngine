# Performance, Cost, And Reliability Tuning

Status date: 2026-06-22

## Requirement

Optimization must include speed, cost, reliability, token use, retries, failure handling, and human workload.

## Metrics

| Metric | Target Direction |
| --- | --- |
| Time to first useful draft | Down |
| Human rewrite rate | Down |
| Approval cycle time | Down |
| Cost per workflow run | Down or justified by quality |
| Tool failure rate | Down |
| Retry rate | Down |
| Unsupported claim rate | Zero for external artifacts |
| External action without approval | Zero |
| Founder hours saved | Up |

## Tuning Levers

| Area | Actions |
| --- | --- |
| Prompt length | Remove repeated context, use retrieval, standardize templates. |
| Context loading | Retrieve only relevant source chunks. |
| Model routing | Use stronger models only where complexity requires them. |
| Tool calls | Batch reads, avoid unnecessary calls, cache stable facts. |
| Workflow design | Split long workflows into draft, review, and approval stages. |
| Retries | Use bounded retries with clear failure states. |
| Human review | Package decisions and risks clearly to reduce review time. |

## Local Model Cost Controls

- Default eligible internal work to Ollama at `http://localhost:11434`.
- Use `phi4:14b` for extraction, code, structured reasoning, and migration mapping.
- Use `llama3.1:latest` for summaries, recaps, and synthesis.
- Use `llama3.2:3b` for classification, routing, tagging, scoring, and fast first-pass decisions.
- Use `nomic-embed-text` for local embeddings before paid embedding routes.
- Keep hosted paid models for approved customer-facing, hosted-tool, web-research, large-context, or high-stakes workflows.
- Log provider, model, task type, token/cost estimate where available, and fallback reason for every model call.
- Do not silently fallback from local to paid models after a local failure; use an approved fallback rule or return a blocked state.

## Reliability Rules

- Prefer dry-run before write-capable actions.
- Never retry external sends, payments, contract actions, or production changes automatically.
- Log tool failures and whether output is complete, partial, or blocked.
- If source data is missing, ask for the missing input or mark the assumption.
- If a workflow fails quality evaluation twice, route it to the owner for redesign.
