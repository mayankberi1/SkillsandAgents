---
name: software-development-code-simplification
description: "Assess unnecessary complexity without weakening required behaviour."
---

# software-development-code-simplification

## Activation and inputs

Assess unnecessary complexity without weakening required behaviour. Inputs: Approved scope and actual implementation/design. Read applicable central AGENTS.md; this capability grants no additional authorisation.

After coding, run this review automatically with testing, code review and security review. Run the checks in parallel when possible. Do not wait for user approval to start them.

## Procedure

Compare the actual diff with the existing feature, its related callers, and its approved shared owner. Search beyond the edited files for another implementation of the same rule. Check whether an ordinary correction would need edits in more than one place. If a follow-on feature is already approved, check what it would need to add. Compare any new component with a direct call or a small change to the owner. Record concrete duplication or unnecessary layers as findings with file references and the smallest safe correction. Make authorised in-scope reductions and propose larger changes. Re-run checks for changed behaviour and retain the required safeguards.

## Stage review

Send this stage's output and evidence to `software-development-coordinator` for a separate review before advancing. Check that proposed reductions preserve the requirements and the safeguards. Record which changes need user approval. The coordinator records the decision and any approval needed.

## Outputs and boundaries

Simplification assessment, justified exceptions and scoped proposals. Include decisions, deliverable references, evidence, risks/blockers and next action. Does not authorise cleanup or remove required safeguards.
Before you write any direct response to me, ensure it is written in ASD-STE100 Simplified Technical English, do not use techno-babble of any kind, do not physicalize things, always use the simplest turn of phrase, no need for synonymous phrases for variety, and use active voice.
Be concise and minimalist.
