# Trace Review Checklist

Use this checklist for every demo, pilot, or reviewer run.

- Trace has a stable run ID.
- Intake span records mode, user role, tenant scope, and worker reference.
- Authorization check occurs before evidence retrieval.
- Tool outputs are redacted or summarized when sensitive.
- Narrative generation references evidence identifiers.
- Guardrail span records no-invention and sensitive-data checks.
- Human review pause appears before publish or archive actions.
- Failure paths are visible and recoverable.
- Reviewer feedback is linked to the eval case backlog.

