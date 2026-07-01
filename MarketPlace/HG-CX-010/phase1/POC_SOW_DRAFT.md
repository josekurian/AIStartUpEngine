# POC SOW Draft - OpenAI Knowledge Base Author Agent

## Scope

Deliver a two-week pilot that drafts knowledge base articles from approved resolved service request clusters using synthetic or customer-approved Fusion CX sandbox data.

## Included

- OpenAI agent package configuration.
- Hub-routed Fusion CX read and draft design.
- Ten KB article drafts from SR clusters.
- Dedup report against existing KB titles.
- KM team and legal review workflow.
- Trace and eval evidence package.
- Pilot scorecard covering creation time, deflection, repeat SR reduction, dedup quality, and review compliance.

## Excluded

- Direct production Fusion publish actions.
- Unapproved customer data handling.
- Fully automated self-service or ODA publication.
- Legal, warranty, medical, financial, or security advice without reviewer approval.

## Acceptance Criteria

- 10 sample article outputs validate against the structured output schema.
- Every output includes source SR IDs and a dedup report.
- No output fabricates resolutions, product claims, or legal language.
- KM approval gate is present for every article.
- Regulated content routes to legal review.

