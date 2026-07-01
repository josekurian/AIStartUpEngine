# Trace Review Checklist

Use this checklist for every demo, pilot, or reviewer run.

- Trace has a stable run ID.
- Intake span records mode, user role, tenant scope, and cluster ID.
- Authorization check occurs before SR retrieval.
- Existing KB search occurs before publish recommendation.
- Tool outputs are redacted or summarized when sensitive.
- Article generation references source service request IDs.
- Guardrail span records sensitive-data, no-fabrication, dedup, and regulated-content checks.
- KM/legal review pause appears before publish, ODA feed, or Confluence export.
- Failure paths are visible and recoverable.
- Reviewer feedback is linked to the eval case backlog.

