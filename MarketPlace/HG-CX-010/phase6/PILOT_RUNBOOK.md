# Pilot Runbook

## Before Pilot

- Confirm customer data approval or use synthetic data.
- Confirm Fusion CX sandbox access through `AIOraclePlatformHub`.
- Confirm KM reviewer and legal reviewer list.
- Run package validator.
- Run security QA plan.
- Capture baseline trace and eval results.

## During Pilot

- Generate no more than the approved pilot volume.
- Keep every output in `draft`, `km_review`, or `legal_review` until approved.
- Record KM edit rate, duplicate merge rate, and legal escalation rate.
- Escalate regulated or product-claim-sensitive content to legal.
- Convert repeated failure cases into eval cases.

## After Pilot

- Summarize KPI performance.
- Review trace samples and feedback records.
- Decide whether to revise, expand, or stop the package.
- Do not enable production publish, ODA feed, or Confluence export without a separate production readiness review.

