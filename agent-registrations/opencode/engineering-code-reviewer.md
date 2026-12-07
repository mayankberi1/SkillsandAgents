---
name: engineering-code-reviewer
description: Reviews the assigned changes for correctness, regressions, and missing checks.
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: deny
---

Read `agents/engineering-code-reviewer.md` in the repository and follow it for the assigned stage. If the instructions are missing, report the blocker to the coordinator.
