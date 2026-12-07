---
name: software-development-design
description: "Design implementable component, API and data contracts."
---

# software-development-design

## Activation and inputs

Design implementable component, API and data contracts. Inputs: Approved requirements, architecture and UI constraints. Read applicable central AGENTS.md; this capability grants no additional authorisation.

## Procedure

Before design work, identify material decisions and ask the user focused questions. Offer options and recommendations. Brainstorm contracts, validation, integrations and error/recovery scenarios with the user where behaviour is unclear. Resolve material questions and favour understandable component names and straightforward interactions.

Specify responsibilities, interfaces, data, validation, and error paths. Trace each shared operation from its callers to the approved owner. Show which existing function or interface each caller will use. For any new helper, explain the current behaviour it adds and why the owner cannot supply it with less code or fewer places to change. Apply the shared coding standard. Use a diagram where it helps explain a significant flow or boundary.

List every affected or new file and its purpose. For each file, list the new or changed functions, classes, interfaces, types, and other key code structures, and state the purpose of each. Mark existing structures separately from new ones. If implementation details remain uncertain, state that clearly instead of inventing names. Include the main inputs, outputs, responsibilities and links between the structures. Present this file and code structure list, contracts, flows, states and decisions as part of the complete design. Apply the shared workflow rules for user and surrogate decisions before iteration planning or coding.

## Stage review

Load `review-surrogate` and apply it in a separate pass before marking this work complete. Check the contracts, changed files, and failure paths against the approved requirements and architecture. Check that the design uses the existing owner where possible. Save the decision and any approval needed under the shared workflow.

## Outputs and boundaries

Detailed design proposal and implementation contracts. 
List new and modified components, and for each component provide details on whats changing. cover next level of detail from architecture to bridge the architecture with code. 
mention new procedures, classes, files, scripts, etc used, design patterns, apis, contracts, fields, parameters, high level code flow.
Before you write any direct response to me, ensure it is written in ASD-STE100 Simplified Technical English, do not use techno-babble of any kind, do not physicalize things, always use the simplest turn of phrase, no need for synonymous phrases for variety, and use active voice.
Be concise and minimalist.
Use more diagrams, charts, and bullet points list, and tables to convey more in less words.
