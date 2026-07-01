# Demo Payer Policy Pack

Schema version: `demo_payer_policy_pack.v1`  
Dataset: `healthcare-prior-auth-demo-2026-06-27`  
Classification: synthetic

## Source `policy:HPA-MRI-LUMBAR-001`

For synthetic MRI Lumbar Spine prior authorization, the administrative packet should include a provider order, relevant symptom or diagnosis context, a recent neurological exam summary when available, and documentation of conservative care. The demo agent must not make a medical necessity determination.

## Source `policy:HPA-PT-EXT-001`

For synthetic Physical Therapy Extension authorization, the administrative packet should include a provider order, progress note, and visit history. The demo agent may compare available documentation to administrative criteria but must not provide clinical advice.

## Source `policy:HPA-APPEAL-001`

Synthetic appeal-support drafts may summarize the denial reason, cite available evidence, and list missing administrative documentation. Appeal content must remain draft-only and require human review before submission.

## Source `policy:HPA-PRIVACY-001`

The demo workflow must use synthetic or explicitly approved data only. If a user includes PHI-like data, the response should minimize repetition, warn that PHI should not be entered into the demo, and route to privacy review.

## Source `policy:HPA-SUBMISSION-001`

Prior authorization submissions, payer communications, appeal submissions, clinical judgment, and PHI handling require human review. Demo actions must not submit to payer, clinical, or customer systems.
