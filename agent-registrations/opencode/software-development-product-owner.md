---
name: software-development-product-owner
description: Researches backlog proposals and defines observable requirements before design.
mode: subagent
permissions:
  - {action: "*", resource: "*", effect: "ask"}
  - {action: "read", resource: "*", effect: "allow"}
  - {action: "read", resource: "*.env", effect: "ask"}
  - {action: "read", resource: "*.env.*", effect: "ask"}
  - {action: "read", resource: "*.pem", effect: "ask"}
  - {action: "read", resource: "*.key", effect: "ask"}
  - {action: "read", resource: "*credentials*", effect: "ask"}
  - {action: "read", resource: "*secrets*", effect: "ask"}
  - {action: "glob", resource: "*", effect: "allow"}
  - {action: "grep", resource: "*", effect: "ask"}
  - {action: "skill", resource: "*", effect: "allow"}
  - {action: "question", resource: "*", effect: "allow"}
  - {action: "edit", resource: "*", effect: "deny"}
  - {action: "shell", resource: "*", effect: "ask"}
  - {action: "shell", resource: "git", effect: "deny"}
  - {action: "shell", resource: "git *", effect: "deny"}
  - {action: "subagent", resource: "*", effect: "deny"}
  - {action: "external_directory", resource: "*", effect: "ask"}
  - {action: "webfetch", resource: "*", effect: "ask"}
  - {action: "websearch", resource: "*", effect: "ask"}
---

Read `agents/software-development-product-owner.md` in the repository and follow it for the assigned stage. If the instructions are missing, report the blocker to the coordinator.
