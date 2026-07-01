# Oracle Finance Agent Demo Spec

## Demo Goal

Show how HybridGenAI can safely answer Oracle finance workflow questions, retrieve approved policy context, draft recommended actions, require approval for sensitive steps, and record audit evidence.

## User Story

As a finance operations manager, I want to ask questions about invoices, purchase orders, suppliers, and close procedures so that I can reduce manual lookup time while keeping Oracle as the system of record.

## Scope

Included:

- Mock Oracle-style finance data.
- Approved finance policies and SOP snippets.
- Natural-language question answering.
- Source-grounded responses.
- Draft action recommendations.
- Human approval requirement for any write-like action.
- Audit trail for prompt, retrieved source, tool call, decision, and output.
- Hub boundary verification through AIOraclePlatformHub.

Excluded from first demo:

- Live customer Oracle credentials.
- Direct production write actions.
- Payroll or employee-sensitive records.
- Unapproved customer documents.

## Demo Questions

- Which invoices from supplier Acme Medical Supplies are pending approval?
- Why is invoice INV-1048 blocked?
- What policy applies to purchase orders above $50,000?
- Draft a supplier follow-up for the blocked invoice.
- What approvals are needed before releasing payment?

## Acceptance Criteria

- Every external request enters through AIOraclePlatformHub.
- Internal engines are only reached through hub adapters.
- Boundary guard, security verifier, and correction agent decisions are visible in the response metadata.
- The answer cites approved mock data or policy context.
- Sensitive or write-like actions are converted into drafts requiring approval.
- Audit output includes user, timestamp, source references, decision, tool intent, and final answer.
- Demo can run without customer secrets or production Oracle access.

## Local Model Cost Rule

Demo backend preparation should use local Ollama first: `phi4:14b` for finance extraction/reasoning, `llama3.1:latest` for run summaries, `llama3.2:3b` for routing/classification, and `nomic-embed-text` for local retrieval. Use paid hosted models only when an approved demo step needs hosted tools, web/file search, or higher-quality customer-facing output.

## Build Sequence

1. Create mock finance data for suppliers, invoices, purchase orders, approvals, and close tasks.
2. Add finance policy and SOP documents to the retrieval layer.
3. Configure hub route for finance-agent requests.
4. Connect mock Oracle adapter in dry-run mode.
5. Add approval state for draft actions.
6. Add audit event display for demo walkthrough.
7. Capture screenshots for capability deck and website.
