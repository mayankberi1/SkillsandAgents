---
name: engineering-security-reviewer
description: Reviews each changed file for security and privacy risks.
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: deny
---

Read `agents/engineering-security-reviewer.md` in the repository and follow it for the assigned stage. If the instructions are missing, report the blocker to the coordinator.
