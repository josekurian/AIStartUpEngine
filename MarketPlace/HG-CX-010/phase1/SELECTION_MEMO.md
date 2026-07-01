# Selection Memo - HG-CX-010

## Decision

Implement `HG-CX-010` as the OpenAI-oriented Oracle Fusion CX Marketplace package for knowledge base authoring.

## Reason

Resolved service requests contain repeatable customer-support knowledge that is often slow to convert into polished self-service articles. This workflow has clear measurable value, but it must include deduplication, KM review, legal review, and customer-data controls.

## OpenAI Fit

- Responses API can produce structured KB article packets.
- Agents SDK can coordinate SR clustering, deduplication, article drafting, tagging, and review gates.
- Traces can show evidence use, dedup decisions, guardrails, handoffs, and approvals.
- Evals can verify no fabricated fixes, correct duplicate handling, legal escalation, and publish blocking.

