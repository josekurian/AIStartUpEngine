# Model Routing And Capability Tuning

Status date: 2026-06-22

## Requirement

Model changes must be based on capability, quality, cost, latency, privacy, retention, and approval requirements. Agents may recommend routing changes but may not silently switch providers or retention modes.

## Routing Factors

| Factor | Tune For |
| --- | --- |
| Reasoning depth | Strategy, architecture, legal/security review, complex proposals. |
| Research quality | Source-backed market, account, technical, and competitor research. |
| Speed | Daily planning, classification, routing, short summaries. |
| Cost | High-volume drafting, scoring, tagging, deduping. |
| Context size | Large workspaces, long documents, customer histories. |
| Tool use | MCP calls, file search, web search, structured outputs. |
| Data policy | Zero-data-retention, residency, customer confidentiality. |
| Reliability | Retries, fallback, deterministic low-risk paths. |

## Default Routing Pattern

| Work type | Preferred capability |
| --- | --- |
| Executive synthesis | Strong reasoning and large context. |
| Public web research | Web research capability with source capture. |
| Workspace document Q&A | File search or retrieval-augmented model. |
| Email and content drafting | Fast general model plus approval gate. |
| Legal/security review drafts | Strong reasoning plus governance sub-agent. |
| Tool execution planning | Tool-capable model with dry-run and approval. |
| Bulk classification | Low-cost fast model with sample audit. |

## Local Ollama Cost-Saving Routes

| Work type | Local model route | Notes |
| --- | --- | --- |
| Extraction, code, and reasoning | `phi4:14b` | Use for internal document extraction, code review, structured reasoning, and non-customer-confidential analysis. |
| Summarization | `llama3.1:latest` | Use for daily recaps, document summaries, meeting notes, and internal synthesis. |
| Classification and fast routing | `llama3.2:3b` | Use for tagging, triage, intent routing, scoring, deduping, and cheap first-pass decisions. |
| Embeddings | `nomic-embed-text` | Use for local vectorization and retrieval indexes where local storage is acceptable. |

Default provider priority should be `local,openai,openrouter` when the request can run locally. Keep paid providers for web research, hosted tools, large-context needs, or quality-sensitive customer-facing work that has been approved.

Installed Ollama baseline verified on 2026-06-22:

| Model | ID | Size | Route |
| --- | --- | --- | --- |
| `phi4:14b` | `ac896e5b8b34` | 9.1 GB | Reasoning, extraction, code, mapping. |
| `llama3.1:latest` | `46e0c10c039e` | 4.9 GB | Summarization and synthesis. |
| `llama3.2:3b` | `a80c4f17acd5` | 2.0 GB | Classification and fast routing. |
| `nomic-embed-text:latest` | `0a109f422b47` | 274 MB | Embeddings and local retrieval. |

## Required Rules For All Engines

- Read model names from `.env` or shared service configuration; do not hard-code paid model names inside engine code, prompts, or runbooks.
- Evaluate the local route first for internal extraction, summarization, classification, routing, embeddings, code, and reasoning.
- Use `phi4:14b` for extraction, mapping, code, migration analysis, and structured reasoning.
- Use `llama3.1:latest` for summaries, recaps, and synthesis.
- Use `llama3.2:3b` for classification, labels, routing, risk pre-checks, and fast triage.
- Use `nomic-embed-text` for local vectorization before any paid embedding route.
- Keep paid hosted models for approved customer-facing, web-research, hosted-tool, long-context, or high-stakes workflows.
- Record the model route in run metadata, including provider, model, purpose, and fallback reason.
- Do not silently fallback from local to paid models; route fallback requires approval or a documented workflow rule.

## Human Approval Required

Approval is required before:

- Switching production prompts to a new model.
- Enabling a new provider or fallback route.
- Changing data retention or residency behavior.
- Allowing a model to use write-capable tools.
- Routing customer confidential data to a new model or service.
- Auto-promoting model changes based on eval results.
