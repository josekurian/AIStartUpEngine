# Selection Memo - HG-HCM-009

## Decision

Implement `HG-HCM-009` as the first OpenAI-oriented Oracle Fusion Marketplace agent package.

## Reason

The performance review narrative workflow is narrow, high-value, and easy to demonstrate with synthetic HCM data. It has clear user value for managers and HR teams, but it also requires strong guardrails because the content is HR-sensitive.

## OpenAI Fit

- Responses API can produce structured narrative packets with tool-supplied evidence.
- Agents SDK can coordinate evidence gathering, narrative drafting, SMART goal proposal, guardrails, and human review.
- Traces can show reviewers how the agent used evidence, tools, handoffs, and approval gates.
- Evals can verify no invented ratings, correct refusal on unauthorized access, and review pauses before publication.

## Marketplace Fit

- Complements Oracle Fusion HCM Performance Management.
- Keeps live Fusion operations behind `AIOraclePlatformHub`.
- Can be piloted with synthetic or approved sandbox records.
- Produces clear acceptance measures: time saved, review-cycle reduction, satisfaction, and grounded narrative quality.

