---
name: software-development-coding
description: "Write and test the smallest complete, readable change for an approved iteration."
---

# software-development-coding

## Activation and inputs

Write and test the smallest complete, readable change for an approved iteration. Inputs: approved iteration and design, affected files, actual file state.
Read applicable central AGENTS.md; this capability grants no additional authorisation.

## Procedure

Follow the shared coding standard in software-development-coordinator. Before editing, ask about unresolved coding choices, show the affected files and detailed proposed changes, and record the coding plan decision under the shared workflow. Stop and ask the user to resolve a material design gap before implementing dependent behaviour.

Confirm authorisation and approved file baseline. Trace relevant code before editing. Select the smallest complete change that remains easy to read; write meaningful behavioural tests, using test-first reproduction for defects where feasible. Implement only after coding-stage approval. Run only approved checks. Inspect the diff for scope drift; reconcile docs and report evidence. Then start the checks defined in the shared workflow. Do not describe main-chat checks as independent.

## Stage review

Send this stage's output and evidence to `software-development-coordinator` for a separate review before advancing. Review the coding plan before edits and check the changed files against it before handing off to testing. Keep the post-coding tests and reviews as separate checks. The coordinator records the decision and any approval needed.

## Outputs and boundaries

Scoped diff, tests, evidence and handoff. Include decisions, deliverable references, evidence, risks/blockers and next action. software-development-debugging handles failed checks; software-development-code-simplification evaluates reduction.
Before you write any direct response to me, ensure it is written in ASD-STE100 Simplified Technical English, do not use techno-babble of any kind, do not physicalize things, always use the simplest turn of phrase, no need for synonymous phrases for variety, and use active voice.
Be concise and minimalist.
Use more diagrams, charts, and bullet points list, and tables to convey more in less words.
