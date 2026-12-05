# BL-009 — Transaction tagging lifecycle

Current status: **Done**. Date: 2026-11-15. Queue revision 14. The user approved the coding plan and the design update that removes the database version number. The earlier implementation is not present in this checkout; its completion details below are historical and do not verify these files.

## Initial checkout baseline — 2026-11-15

This was the state before coding in this checkout.

| Area | Current evidence |
|---|---|
| Tagging skill | `skills/bank-transaction-tagging/SKILL.md` says tagging is not available. |
| History helper | Current path is `skills/banking-financial-history/scripts/bank_history.py`. It has five tables and no tag fields or `tagging_rules`. |
| Prior approved paths | The implementation plan names `skills/bank-statement-ingestion/`, which is absent. |
| Database format | The current helper does not store or check a database format number. |
| Prior checks | The lifecycle and iteration records report completed implementation and tests, but their code and test paths are absent from this checkout. These results do not verify the current files. |

### User direction — fresh database setup

On 2026-11-15, the user said each skill installation will create a new database from scratch, so a database version number is not needed. The user approved this design revision: do not add `PRAGMA user_version` or a format-1-to-2 version update. New databases use the tagging schema. When setup links an existing database, check its tables and columns. If tagging parts are missing, ask whether to add them or use another database. Add missing parts only after the user agrees, in one transaction, and roll back on failure.

This changes the old design's format-number detail. The approved transaction, rollback, and explicit-consent rules still apply when setup adds missing parts to a linked database. This revision was approved by the user on 2026-11-15. The prior approved design remains in [solution design revision 4](bank-tagging-solution.md), with this newer approval superseding its format-number detail.

## Implementation — complete

- Added the tag fields and `tagging_rules` to `skills/banking-financial-history/scripts/bank_history.py`.
- New histories use the tagging schema. Setup checks a linked history and asks before it adds missing tables or fields. It uses one transaction. No database version number is stored.
- Added bounded tag reads, checked tag/rule saves, and keep/remove checks for shared rules during account deletion.
- Tag saves keep the source, reason and uncertainty when a user confirms a web suggestion. A direct user request can clear all current tags.
- Replaced the unavailable message in the tagging skill and updated the catalog and financial-history instructions.
- Added generated-history tests. Existing CRUD and import tests pass. No export/restore APIs exist in this checkout, so none were added.
- Focused checks and main-chat code, security and simplification reviews pass. Main-chat checks are not independent reviews.

### Changed files

- `skills/banking-financial-history/scripts/bank_history.py` — tagging schema, explicit setup choice for missing tables/fields, bounded tag reads, checked tag/rule saves, and account deletion rule choices.
- `skills/bank-transaction-tagging/SKILL.md` — tagging flow, safe search, save and rule instructions.
- `skills/banking-financial-history/SKILL.md` — missing-field setup and account-rule deletion guidance.
- `skills/CATALOG.md` — current tagging description.
- `tests/bank_statement_ingestion/test_bank_tagging.py` — generated-history checks.
- `docs/product-backlog.md`, `bank-tagging-iterations.md`, `bank-tagging-solution.md`, and this record — checkout and approved design reconciliation.

### Checks and reviews

| Check | Result |
|---|---|
| `python3 -m pytest -q tests/bank_statement_ingestion` | Passed: 25 tests, 12 subtests. |
| `python3 -m compileall -q skills/banking-financial-history/scripts/bank_history.py tests/bank_statement_ingestion/test_bank_tagging.py` | Passed. |
| `git diff --check` | Passed. |
| `ruff` availability | Not available. No package was installed. |

Two test runs found issues and passed after fixes. A rule-result test first failed because the save function treated rule tags as a user entry; the function now accepts tags from a confirmed matching rule. A skill-text test expected a sentence on one line; it now checks the sentence across the line break.

### Review results

These reviews were done in the main chat, so they are not independent.

| File | Code review | Security review | Simplification review |
|---|---|---|---|
| `bank_history.py` | Pass: preserves financial fields, rule scope and source reason. | Pass: fixed queries, bound values, bounded reads, local data only, checked user choices. | Pass: standard library only; direct functions. |
| `bank-transaction-tagging/SKILL.md` | Pass: matches the function inputs and user flow. | Pass: limits search data, treats web pages as evidence, and requires user choices for rules. | Pass: short steps and three read/save functions. |
| `banking-financial-history/SKILL.md` | Pass: setup and account deletion steps match the helper. | Pass: asks before adding missing schema and before shared-rule removal. | Pass: reuses current setup flow. |
| `skills/CATALOG.md` | Pass: matches current skill behavior. | Pass: no private data. | Pass: one row updated. |
| `test_bank_tagging.py` | Pass: checks success and failure cases with generated data. | Pass: temporary data only. | Pass: focused tests. |
| Backlog and iteration records | Pass: status and paths match current work. | Pass: no personal data added. | Pass: concise update records. |
| Solution design | Pass: approved version-number change is clear. | Pass: no personal data added. | Pass: short addendum. |

Follow-up checks confirmed that `tag_reason` meets TAG-005, schema updates check links and database integrity, and web pages are treated as evidence rather than instructions. No review found a blocking issue. BL-009 is complete for the approved code scope. No real history was opened or changed, and no skill was installed.

---

## Historical completion record — 5 November 2026

Lifecycle revision 2. Backlog revision 8. Execution mode: queue. The records below said BL-009 scope revision 2 was complete. This claim does not match the current checkout and is preserved as history.

| Record | Current state |
|---|---|
| Backlog item | BL-009, rank 2, Done |
| Scope approval | APR-BANK-008 approved scope revision 2 |
| Dependency | BL-001 Done; completion evidence in [BL-001 coordinator record](bank-ingestion-step-3-coordinator-plan.md) |
| Queue selection | PLAN-QUEUE-001 r1 selected BL-009 as the highest-ranked eligible Ready item |
| Requirements | Revision 1 approved as APR-ING-REQ-005; revision 2 approved as APR-ING-REQ-006; it removes tag-change history |
| Architecture | Revision 1 approved as APR-ING-ARCH-003, option A |
| Implementation | Steps 1 and 2 are complete under APR-TAG-IT1-001 and APR-TAG-IT2-001 |
| Next action | No queue item was started. `/next` can select the next eligible item. |

The approved scope covers local saved tags, privacy-minimised vendor lookup, user classification when lookup fails, and reusable user-approved tagging rules. Requirements must clarify category choices, review thresholds and names that may identify individuals. Do not change the approved scope or rank. Queue processing may continue only through separately approved stages.

## Step 2 completion — 5 November 2026

The Developer completed the approved tagging functions, separate skill and catalog references. The final fix validates page cursors, preserves account/date filters on each page and limits rule reads to 200 applicable rules. Independent Tester, Code Reviewer and Security Reviewer r4 passed. Focused tests passed: 60 tests and 92 subtests; Python compilation passed. A separate generated check confirmed that 200 matching rules succeed and 201 raises a clear error. The wider ingestion test run had 12 XLSX failures because `defusedxml==0.7.1` is missing; no dependency was installed. Ruff is unavailable. No real history was opened or changed, and the skills were not installed into a user harness. See the [step 2 Coordinator checklist](bank-tagging-step-2-coordinator-plan.md) and the [Tester](bank-tagging-step-2-tester-plan-r4.md), [Code Reviewer](bank-tagging-step-2-code-reviewer-plan-r4.md) and [Security Reviewer](bank-tagging-step-2-security-reviewer-plan-r4.md) records.

BL-009 is Done for the approved code scope. No later queue item or installation/use task was started.

## Requirements revision 1 — approved

Product Owner REQ-BANK-009 r1 completed requirements revision 1. The user approved it without changes. It defines three owners (BL-001, BL-009 and BL-010), the user flow, privacy rules, failure behavior and TAG-001–TAG-010. It proposes common plus custom categories, vendor-only labels when purchase details are unknown, and a clear public source before suggesting one business match. No data fields, web service, command interface or implementation was selected. Architecture review is next.

## Approval — 4 November 2026

The user replied “approved”. Coordinator recorded APR-ING-REQ-005 for requirements revision 1, TAG-001–TAG-010 and the three proposed defaults. No text changed. BL-009 advanced to architecture. The Architect must assess applicable web lookup and privacy boundaries and return an architecture proposal. No design or implementation approval.

## Architecture revision 1 — approved

Architect ARCH-BANK-009 r1 compared runner web search with a controlled provider helper. The user approved option A without changes as APR-ING-ARCH-003. The tagging skill uses approved search when available and sends only a safe business name. Results remain vendor suggestions with source and uncertainty; categories and reusable rules need user confirmation. If search is unsafe, unavailable or unclear, ask the user. No schema, code or tests were selected. See [architecture revision 1](bank-tagging-architecture.md).

## Approval — 4 November 2026

The user replied “approved” to architecture revision 1, option A. Coordinator recorded APR-ING-ARCH-003 without changing the proposal. BL-009 advanced to solution design. Implementation remains unapproved.

The Solution Designer's initial checklist is saved at [the solution design plan](bank-tagging-solution-designer-plan.md). The solution designer will define data records, Python functions, skill steps and failure behavior from the approved requirements and architecture. No source changes or tests are authorized yet.

## Solution design revision 3 — approved

After the user asked why tags need a separate table, the Solution Designer revised the proposal. Current tags go on each transaction row. One `tagging_rules` table stores reusable rules. The design does not keep a separate history of tag changes. The design supports a rule for one account and currency, or for all accounts in this history with one currency. Account rules take priority. A same-currency rule remains if one account is removed, unless the user removes the rule during review.

This still changes BL-001's approved format 1: the transaction table gains fields and the database gains one table. The proposal defines format 2 and a user-approved update. [Solution design revision 3](bank-tagging-solution.md) is approved as APR-ING-DES-004. No code or tests have changed.


The user approved solution design revision 3. Coordinator recorded APR-ING-DES-004. During approval reconciliation, the Coordinator found that approved requirements revision 1 says to keep tag changes. The Coordinator saved requirements revision 2 to remove this conflict and preserve revision 1. The user approved requirements revision 2 as APR-ING-REQ-006. Coordinator set BL-009 In Progress at iteration planning and saved [implementation steps revision 1](bank-tagging-iterations.md). The user then directed that history updates use one database transaction without a separate copy. The Coordinator saved design revision 4 and iteration plan revision 2. The user approved design revision 4 as APR-ING-DES-005 and step 1 as APR-TAG-IT1-001. Step 1 passed independent tests and code and security reviews. The user approved step 2 as APR-TAG-IT2-001 and accepted local storage without encryption for the initial version as APR-TAG-STORE-001. No real history was opened or changed. Step 2 implementation is in progress; it does not permit installation or use on a saved history.


## Iteration plan — revised after transaction update direction

The plan splits BL-009 into two steps. Step 1 adds saved tag fields and reusable rules and tests a format update that commits all changes together or rolls all changes back. Step 2 adds the tagging skill and result flow. Each step needs separate approval. See [implementation steps revision 2](bank-tagging-iterations.md).


## Step 1 implementation — APR-TAG-IT1-001

The user approved step 1 of [implementation plan revision 2](bank-tagging-iterations.md). The scope includes transaction tag fields, `tagging_rules`, a format-1 to format-2 update in one database transaction, and tests. It does not permit an update to a real history or step 2. Coordinator saved [the step 1 coordinator checklist](bank-tagging-step-1-coordinator-plan.md); [Developer checklist](bank-tagging-step-1-developer-plan.md) is saved and acknowledged before source work.
