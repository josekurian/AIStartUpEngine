# HG-CX-010 - OpenAI Knowledge Base Author Agent

Status: OpenAI marketplace package implemented  
Domain: Oracle Fusion CX - Sales & Service  
Primary surface: OpenAI Agents SDK with Responses API runtime  
Execution boundary: `AIOraclePlatformHub`

## Agent Job

Cluster resolved service requests, identify repeatable support patterns, draft knowledge base articles, check for duplicates, assign tags and related products, then pause for Knowledge Management and legal review before publishing or feeding self-service channels.

## Package Contents

| File | Purpose |
| --- | --- |
| `OpenAI-CX-010_Oracle_Demo_Preparation_Guide.docx` | OpenAI demo-preparation guide recreated from the Grok package patterns |
| `agent_manifest_openai.yaml` | OpenAI/Oracle Marketplace manifest |
| `schemas/kb_article_author_output.schema.json` | Structured KB article output contract |
| `evals/openai_eval_plan.md` | Evaluation plan and release gates |
| `phase1/` through `phase6/` | Implementation phase evidence |
| `testing/fixtures/` | Synthetic SR cluster and expected article shape |
| `compliance/` | Oracle-readiness, security, testing, and customer-value evidence |

## Operating Gates

- Demo and pilot data only until a customer data gate is approved.
- No fabricated SRs, resolutions, product names, legal disclaimers, or policy claims.
- Deduplicate against existing knowledge before drafting publish-ready content.
- KM team approval is required before publish or ODA feed use.
- Legal review is required when regulated, contractual, medical, financial, or security-sensitive content is detected.
- Traces and evals are required before marketplace submission.

## Compliance Status

Package controls are satisfied for demo readiness. Oracle certification, customer pilot approval, and marketplace listing still require approved runtime evidence and Oracle/customer review.

Key evidence:

- `compliance/ORACLE_MARKETPLACE_REQUIREMENTS_MATRIX.json`
- `compliance/SECURITY_AND_COMPLIANCE_VERIFICATION.md`
- `compliance/TESTING_AND_VALIDATION_EVIDENCE.json`
- `compliance/CUSTOMER_UNIQUE_VALUE_BRIEF.md`
- `compliance/READINESS_DECISION.md`

