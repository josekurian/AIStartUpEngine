# Upgrade Path

## Patch Release

Use for wording improvements, additional eval cases, minor schema documentation, or demo-script updates. Patch releases must keep the output schema backward compatible.

## Minor Release

Use for new read tools, additional Fusion HCM evidence fields, added language variants, or new reviewer workflow fields. Minor releases require updated traces and regression evals.

## Major Release

Use for production write support, new Oracle modules, changed approval semantics, or changed structured output shape. Major releases require architecture, security, data, eval, and customer approval gates.

## Rollback

Rollback to the prior manifest and schema version if schema validation, authorization, trace review, or human approval behavior regresses.

