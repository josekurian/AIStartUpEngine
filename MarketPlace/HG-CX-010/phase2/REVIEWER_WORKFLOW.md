# Reviewer Workflow

## Required Sequence

1. Confirm user role, tenant, and SR cluster scope.
2. Gather approved resolved SR evidence and existing KB candidates through Hub read tools.
3. Generate a structured KB article packet.
4. Run sensitive-data, no-fabrication, deduplication, and regulated-content checks.
5. Present draft to KM reviewer.
6. Route to legal reviewer if regulated or policy-sensitive content is flagged.
7. Create draft, publish, export, or sync only after explicit approval.

## Review Statuses

- `draft`: Generated but not reviewed.
- `km_review`: Waiting for KM team decision.
- `legal_review`: Waiting for legal approval.
- `approved`: Approved for the specific downstream action in the approval packet.
- `rejected`: Returned for revision or blocked.

## Approval Packet Fields

- Cluster ID.
- Source service request IDs.
- Article title and version.
- Dedup report.
- Risk flags.
- Requested action.
- Approver role.
- Expiration or revalidation date.

