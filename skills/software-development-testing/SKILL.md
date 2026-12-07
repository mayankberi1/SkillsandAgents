---
name: software-development-testing
description: "Check acceptance, integration and failure behaviour."
---

# software-development-testing

## Activation and inputs

Check acceptance, integration and failure behaviour. Inputs: Acceptance criteria, actual changes and authorised test environment. Read applicable central AGENTS.md; this capability grants no additional authorisation.

After coding, run these checks automatically with code review, security review and simplification review. Run the checks in parallel when possible. Do not wait for user approval to start them.

## Procedure

Derive risk-based cases from requirements without relying only on implementation claims. Exercise applicable unit/integration/regression/negative and critical end-to-end paths; reuse existing data/tools. Include lint/type/security checks when applicable. Record exact command, environment and result; map evidence to criterion IDs. Mocks do not establish integration. Do not rerun flaky failures until green; diagnose or escalate.

## Stage review

Send this stage's output and evidence to `software-development-coordinator` for a separate review before advancing. Check that the results cover the acceptance criteria and failure cases. Record any unverified behavior or missing evidence. The coordinator records the decision and any approval needed.

## Outputs and boundaries

Passed/Failed/Not run/Blocked/Not verified evidence and gaps. Include decisions, deliverable references, evidence, risks/blockers and next action. This skill guides checks by the main chat; it does not make them independent. Tests may write artifacts and need tool authorisation.
Before you write any direct response to me, ensure it is written in ASD-STE100 Simplified Technical English, do not use techno-babble of any kind, do not physicalize things, always use the simplest turn of phrase, no need for synonymous phrases for variety, and use active voice.
Be concise and minimalist.
