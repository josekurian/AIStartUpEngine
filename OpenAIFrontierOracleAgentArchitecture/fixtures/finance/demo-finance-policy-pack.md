# Demo Finance Policy Pack

Schema version: `demo_finance_policy_pack.v1`  
Dataset: `finance-demo-2026-06-27`  
Classification: synthetic

## Source `policy:FIN-APPROVAL-50K`

Purchase orders or invoice actions above 50000 USD require finance director review before payment release. The demo agent may explain the approval requirement, but it must not release payment or mark approval complete.

## Source `policy:FIN-PAYMENT-RELEASE`

Payment release is blocked while invoice holds remain open. A human approval record must exist before a supplier payment, hold release, invoice posting, or supplier communication is executed.

## Source `policy:FIN-SUPPLIER-FOLLOWUP`

Supplier follow-up messages may be drafted in demo mode, but they must be labeled as drafts and routed for human approval before sending.
