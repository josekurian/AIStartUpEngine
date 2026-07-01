# HG-HCM-009 - OpenAI Performance Review Narrative Agent

Status: OpenAI marketplace package created  
Domain: Oracle Fusion HCM  
Primary surface: OpenAI Agents SDK with Responses API runtime  
Execution boundary: `AIOraclePlatformHub`

## Agent Job

Generate manager-ready performance review narratives from authorized Oracle Fusion HCM performance data. The agent produces a concise executive summary, evidence-backed strengths, development themes, and proposed SMART goals, then pauses for manager review before anything is shared or published.

## Package Contents

| File | Purpose |
| --- | --- |
| `OpenAI-HCM-009_Performance_Review_Narrative_Implementation_Plan.docx` | Main implementation plan recreated as an OpenAI version |
| `agent_manifest_openai.yaml` | Marketplace manifest for the OpenAI/Oracle agent package |
| `schemas/performance_review_narrative_output.schema.json` | Structured output contract |
| `evals/openai_eval_plan.md` | Evaluation plan and release gates |
| `docs/` | Supporting documents for future evidence |
| `traces/` | Trace exports or trace notes for reviewed runs |
| `archive/` | Optional retired or prior reference material |

## Operating Gates

- Demo and pilot data only until a customer data gate is approved.
- No invented ratings, competencies, goals, or employment facts.
- Human approval required before narrative publication or customer delivery.
- HR and manager-role authorization must be checked before evidence gathering.
- Traces and evals are required before marketplace submission.

## Compliance Status

Package controls are satisfied for demo readiness. Oracle certification, customer pilot approval, and marketplace listing still require approved runtime evidence and Oracle/customer review.

Key evidence:

- `compliance/ORACLE_MARKETPLACE_REQUIREMENTS_MATRIX.json`
- `compliance/SECURITY_AND_COMPLIANCE_VERIFICATION.md`
- `compliance/TESTING_AND_VALIDATION_EVIDENCE.json`
- `compliance/CUSTOMER_UNIQUE_VALUE_BRIEF.md`
- `compliance/READINESS_DECISION.md`
