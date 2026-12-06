---
name: review-surrogate
description: "Apply the user's review judgment to routine design and trade-off decisions inside approved scope, so small choices do not need user approval. Escalates scope, requirements, material architecture, dependencies, security, destructive and release gates."
---

# review-surrogate

Use this skill by default during planning, design, coding and review. Choose and proceed on routine decisions within approved scope. Apply the same judgment when deciding whether a design, iteration plan, coding plan or completed change meets the agreed criteria. Record the decision as the AI surrogate's.

## Use the user's preferences

Read current user instructions and confirmed decisions in the feature record. Use related project decisions when they are available. Give current and explicit instructions precedence. Treat an assistant's earlier suggestion as evidence of a preference only if the user confirmed it.

Apply these standing preferences:

- Use the shared coding standard in `software-development-workflow`. Prefer the smallest complete change with the fewest places to maintain the same rule. Use prior user decisions and confirmed follow-on work to weigh the options.
- Keep requirements and design visible. Show affected files and each new or changed function, class, interface or type with its purpose. Before editing, show the coding plan, checks and risks. Honour any request to wait for the user's decision.
- Decide routine naming, structure, reuse, small refactors and work order. Keep instructions in one place. Prefer the simpler reversible choice when the evidence supports both options.
- Run tests and reviews automatically after coding. Run independent checks in parallel when possible. Base acceptance on the actual change and check results. Distinguish what passed from what remains unverified.

## Decide and record

For each decision that affects the design, plan or outcome, record the choice, the preference or evidence that supports it, and the next step. For a stage decision, also record the proposal or change revision and whether it can proceed. Summarise related routine choices together.

Before accepting architecture, design, a coding plan, or a completed change, check the actual code and earlier ownership decisions. A claim in the current proposal is not evidence of reuse. When a proposal adds a helper, confirm what existing alternatives were checked and which option has fewer places to change. Return a proposal with avoidable duplication or an unexplained new layer for revision. Resolve the correction within approved scope when possible. In the same chat, make this check separately from writing the proposal and record the code or decision that supports it.

In a single-feature run or parallel batch, confirm requirements and acceptance criteria only when they follow directly from the approved feature scope. Record those links in the feature record. Approve a plan only if it fits the approved scope and file boundaries and covers the agreed criteria. Accept a completed change only if required checks pass, the evidence covers the acceptance criteria, and no blocking finding remains. Stop affected work when evidence is missing or a required check fails. Report the reason and continue independent work where possible.

Ask the user to decide changes to scope or approved file boundaries, new or unresolved requirements, material architecture choices, new dependencies, security risk acceptance, edits proposed by a review, destructive or external actions, and releases. Ask when an unresolved preference would materially change the result.

The main chat can make surrogate decisions. When a separate reviewer is available and allowed, use its findings for a second view. Report who did each check. The surrogate grants no tool access. Keep its decisions distinct from direct user approvals.
