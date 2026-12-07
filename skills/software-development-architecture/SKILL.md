---
name: software-development-architecture
description: "Evaluate boundaries, dependency direction and architectural alternatives."
---

# software-development-architecture

## Activation and inputs

Evaluate boundaries, dependencies, and architectural alternatives. Apply the shared coding standard in `software-development-coordinator`.
Inputs: Approved requirements and existing architecture/code. 
Read applicable central AGENTS.md; this capability grants no additional authorisation.

## Procedure

Find the approved owner of each responsibility. Read its current code, callers, and earlier decisions before proposing a new component. Check security, reliability, and dependency direction where they affect the choice.

For a material choice, compare at least two credible options. Start with using the existing owner and extending it only as needed. List the production code paths that each option changes and where the next approved caller would need edits. Prefer one owner for a rule and a direct call to it. Use confirmed follow-on work in this comparison. Ask the user about unresolved material choices under the shared workflow rules. If the existing design already works, cite the code and decision and proceed under those rules. Document material boundaries and data flow in a diagram when it helps.

## Stage review

Send this stage's output and evidence to `software-development-coordinator` for a separate review before advancing. Check ownership, boundaries, reuse, and the alternatives against the actual code. Record which choices the user must approve. The coordinator records the decision and any approval needed.

## Outputs and boundaries

Architecture proposal, alternatives and constraints. 
List new and modified components, assets, APIs, Microservices, tech stack, layers, inscope, architecure patterns, and out of scope architecture.
List impacted components and files (new or existing).
Create and maintain a architecture diagram. Split the diagram in parts if it becomes too big.
Before you write any direct response to me, ensure it is written in ASD-STE100 Simplified Technical English, do not use techno-babble of any kind, do not physicalize things, always use the simplest turn of phrase, no need for synonymous phrases for variety, and use active voice.
Be concise and minimalist. 
Use more diagrams, charts, and bullet points list, and tables to convey more in less words.
