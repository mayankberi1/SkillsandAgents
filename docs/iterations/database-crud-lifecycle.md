# Database CRUD lifecycle — BL-015

Date: 2026-11-15  
Backlog scope: BL-015, revision 5 (requirements, architecture, and solution design approved)  
Execution mode: single  
Approved queue revision: 9 (unchanged; BL-015 is not in that queue)  
Current stage: complete
Stage status: Done

## Goal

Expose database setup and row operations for the financial history to the LLM. Refactor the existing import functions to use these operations without changing their validation or import results.

## Evidence checked

- `skills/banking-financial-history/scripts/bank_history.py` creates and writes to five SQLite tables: `accounts`, `files`, `statements`, `statement_records`, and `transactions`.
- `create_history`, `save_account`, and `save_statement` execute SQL directly. The import path validates amounts and dates, reconciles balances, avoids repeat imports, and writes a statement in one transaction.
- `skills/banking-financial-history/SKILL.md` already defines a settings file path and a `history_directory` setting. It says to preserve other settings and to inspect an existing database before use. It does not yet describe CRUD tools.
- `tests/bank_statement_ingestion/test_statement_upload.py` checks existing import and validation behaviour. No tests were run for this planning stage.
- `tools/database.py` is empty. This feature targets `bank_history.py`; changing `tools/database.py` is not in the current scope.

## Scope summary

- Work in `bank_history.py` and the financial-history skill.
- Support five tables: `accounts`, `files`, `statements`, `statement_records`, and `transactions`.
- Provide setup and settings functions, plus per-table Create, Read, Update, and Delete functions.
- Refactor imports to use shared database helpers and preserve current import behavior.
- Use the approved `user_comment`, delete, and Read rules in the requirements below.

## Stage record

| Stage | Status | Evidence / result |
|---|---|---|
| Backlog | Done | BL-015 scope revision 1 was approved; scope revision 2 adds `user_comment` and the safe database update under APR-DB-SCOPE-002. |
| Requirements revision 1 | Done | DBR-001–DBR-007 approved as APR-DB-REQ-001 on 2026-11-13. |
| Requirements revision 2 | Done | DBR-008–DBR-009 approved as APR-DB-REQ-002 on 2026-11-13. |
| Requirements revision 3 | Done | DBR-010–DBR-011 approved as APR-DB-REQ-003 on 2026-11-13. |
| Requirements revision 4 | Done | DBR-012 approved as APR-DB-REQ-004 on 2026-11-13. |
| Requirements revision 5 | Done | DBR-013 approved as APR-DB-REQ-005 on 2026-11-14. |
| Architecture revisions 1–5 | Done | Approved as APR-DB-ARCH-001–APR-DB-ARCH-005. |
| Solution design revision 5 | Done | Approved as APR-DB-DES-005 on 2026-11-14. |
| Iteration planning revision 1 | Done | Approved as APR-DB-IT-001 on 2026-11-14. |
| Coding | Done | Approved as APR-DB-CODE-001 on 2026-11-15. Both approved files changed. `git diff --check` passed. |
| Checks | Done | Original checks passed. After the approved fix, a concurrent Create/Update check passed; 12 statement-upload tests and 12 subtests passed; Python compilation and `git diff --check` passed. Ruff was not available. No test files changed. |
| Code review | Done | User approved review on 2026-11-15. Review found a concurrency defect in Create and Update: both validate linked rows before opening a write transaction. See finding below. |
| Remediation | Done | User approved the fix. `_create_row` and `_update_row` now run `BEGIN IMMEDIATE` before validation. |
| Follow-up reviews | Done | Code review, security review, and simplification review by the main chat found no remaining issue in the fix. These were not independent reviews. |
| Completion | Done | Checks passed, records updated, and no blocking finding remains. BL-015 is Done. |

## Code review finding

**Severity: P1 — data integrity.** In `_create_row` and `_update_row`, link checks run before a write transaction begins. Under the default SQLite transaction mode, a `SELECT` does not start a transaction; the later `INSERT` or `UPDATE` starts one. Two concurrent calls can therefore pass the same link check and save conflicting links. For example, both calls can accept one source record before either inserts a transaction.

**Recommended fix:** run `BEGIN IMMEDIATE` in both public write paths before row validation. This matches the existing transaction handling in `_delete_row`, `save_account`, and `save_statement`. Recheck the affected behavior after the fix. The user must approve remediation before code changes.

**Evidence:** `bank_history.py` lines 577–590, 611–620, 594–608, and 747–757. Python 3.14 `sqlite3` documentation says legacy transaction control starts transactions before DML, not before `SELECT`: [Python sqlite3 transaction control](https://docs.python.org/3.14/library/sqlite3.html#transaction-control).

**Review scope:** the two approved source files, surrounding database helpers, approved design, and test evidence. `git diff --check` passed. Existing tests passed before this review. No source changes were made during review. No independent review was performed. The existing checks do not cover concurrent CRUD calls.

## Approved fix and follow-up evidence

The user approved the fix and required checks on 2026-11-15. Before the fix, a temporary-data check held both Create calls after link validation. Both calls saved a transaction for the same source row. After the fix, a concurrent account Update and transaction Create check passed: one call succeeded, one call was rejected, and saved rows stayed consistent.

| Check | Result |
|---|---|
| `pytest -q tests/bank_statement_ingestion/test_statement_upload.py` | 12 passed; 12 subtests passed. |
| `python3 -m compileall -q skills/banking-financial-history/scripts/bank_history.py` | Passed. |
| `git diff --check` | Passed. |
| `ruff check skills/banking-financial-history/scripts/bank_history.py` | Not run: Ruff is not installed. |

No test files changed. Checks used temporary data only. No real financial history was used.

## Approved architecture and solution design — revision 5

Scope: BL-015 revision 5. Requirements: DBR-001–DBR-013. The architecture and design stages are approved.

### Architecture

#### Components and boundaries

```mermaid
flowchart LR
    User --> Skill[Financial-history skill]
    Skill --> Runner[Existing Python runner]
    Runner --> API[Public functions in bank_history.py]
    API --> Shared[Private database helpers]
    Shared --> DB[(One selected SQLite history)]
    Shared --> Config[Existing settings file]
    DB --> Result[Rows or operation result]
    Result --> Skill
```

| Component | Role | Boundary |
|---|---|---|
| Financial-history skill | Chooses calls, asks setup questions, explains results. | Does not build SQL or write to SQLite directly. |
| Existing Python runner | Calls plain Python functions for the skill. | No new runner, service, LangChain tool, or MCP server. |
| `bank_history.py` public API | Provides setup and per-table CRUD functions. | Fixed table and field definitions; no caller-selected table for Read. |
| Private database helpers | Validate, build SQL, manage transactions, settings and access checks. | Use fixed definitions and bound values. |
| SQLite history | Stores the five approved tables. | Only `transactions.user_comment` may be added to an existing schema. |
| Existing settings file | Stores `history_directory`. | Preserve all other settings. |

**Technology and layers:** Python standard library, SQLite, current Python runner, and existing settings file. No new dependency or service.

**In scope:** database setup or linking, settings update, per-table Create/Read/Update/Delete, import refactoring, and skill instructions.

**Out of scope:** `tools/database.py`, installers, new tables, general schema migration, new service or tool framework, financial calculations, and changes to statement extraction.

#### Main risks and controls

| Risk | Control |
|---|---|
| Wrong database selected | Validate before updating settings; ask about missing tables; preserve prior settings on failure. |
| Partial import or delete | Use one transaction for each complete write operation. |
| Delete removes useful source evidence | Keep source record on transaction delete; never delete files from disk. Follow fixed child-first rules. |
| Read expression accesses other data or changes data | Read-only connection, fixed table, SQLite authorizer, validated columns and bound values. |
| Large Read result | Current approved behavior returns all matches; no limit is in scope. |

### Solution design

#### Files and code structures

| File | Existing code | New or changed code | Purpose |
|---|---|---|---|
| `skills/banking-financial-history/scripts/bank_history.py` | `HistoryError`; current schema; `create_history`; `save_account`; `save_statement`; validation and import helpers. | `SetupResult`, `DeleteResult`; setup functions; 20 table-specific CRUD functions; `_CREATE_TABLES` and `_TABLES`; settings, connection, schema, row, Read-authorizer, and delete helpers. Refactor `save_account` and `save_statement` to use shared helpers. | Own database setup and operations. Keep imports atomic. |
| `skills/banking-financial-history/SKILL.md` | Setup, settings, import, saved-data query, privacy, and correction instructions. | Setup choice steps; table-to-function map; Read inputs and summaries; direct-request and error rules. | Guide the LLM to the correct function and response. |

**Data types:** `SetupResult` contains `status`, `history_directory`, `missing_tables`, and `message`. `DeleteResult` contains `deleted`, `requested_table`, `requested_id`, and deleted row IDs by table.

**Setup and private functions:**

| Function or structure | State | Purpose |
|---|---|---|
| `create_history` | Existing, changed | Create a new database without changing settings. |
| `link_history`, `update_history_config` | New public functions | Check/link an existing database and select a ready history. |
| `_CREATE_TABLES`, `_TABLES` | New fixed definitions | Store table SQL and field validation rules. |
| `_settings_path`, `_read_settings`, `_write_settings` | New private functions | Read settings and update only `history_directory`. |
| `_resolve_history`, `_connect_history` | New private functions | Resolve the selected history and open read/write connections. |
| `_ensure_history_schema` | New private function | Check five tables and apply only the approved comment-column change. |
| `_insert_row`, `_update_row_on_connection`, `_delete_linked_rows` | New private functions | Validate and write rows; delete linked rows in the approved order. |
| `_read_table_rows`, `_read_authorizer`, `_validate_selected_columns` | New private functions | Read one fixed table, restrict SQLite access, and check selected fields. |
| `_upsert_account`, `_save_file`, `_save_statement`, `_delete_unaccepted_records` | New private functions | Keep import writes on shared operations and preserve safe retry behavior. |
| `save_account`, `save_statement` | Existing, changed | Use shared helpers; preserve current import behavior. |

The 20 row-operation functions are new. Each table has one Create, Read, Update, and Delete function. For Read, use singular names: `read_account`, `read_file`, `read_statement`, `read_statement_record`, and `read_transaction`.

**Required Create fields:** `accounts`: `alias`, `identity_evidence`, `currency`, `precision`; `files`: `content_hash`, `size`, `format`, `original_name`, `managed_path`, `copy_state`; `statements`: `file_id`, `section`, `account_id`, `scope`, `reader`, `outcome`, `questions`; `statement_records`: `statement_id`, `fingerprint`, `occurrence`, `kind`, `source_location`, `source_quote`, `reliable_reference`; `transactions`: `account_id`, `amount`, `currency`, `reliable_reference`, `status`, `supporting_record`. Use database defaults for optional fields. Generate `id` when absent.

No other files change. `tools/database.py` and installer files stay unchanged. No dependency is added.

#### Public functions and contracts

| Operation | Public functions | Inputs and result |
|---|---|---|
| Create history | `create_history(history)` | Creates a new five-table database. Refuses to reset an existing history. Returns `SetupResult`; does not update settings. |
| Link history | `link_history(history, create_missing=None)` | Checks an existing database. Reports missing tables; creates only missing tables after the user chooses. Returns `SetupResult`. |
| Save settings | `update_history_config(history_directory)` | Rechecks readiness and updates only `history_directory`. Preserves other settings. |
| Create row | `create_account`, `create_file`, `create_statement`, `create_statement_record`, `create_transaction` | `fields` mapping and optional history directory; returns the new row ID. Generate an ID when absent. |
| Read rows | `read_account`, `read_file`, `read_statement`, `read_statement_record`, `read_transaction` | See Read contract below; returns `list[dict[str, object]]`. |
| Update row | `update_account`, `update_file`, `update_statement`, `update_statement_record`, `update_transaction` | Row ID, `changes` mapping, and optional history directory; returns updated row. |
| Delete row | `delete_account`, `delete_file`, `delete_statement`, `delete_statement_record`, `delete_transaction` | Row ID and optional history directory; returns `DeleteResult`, including the requested row and removed child IDs. Missing target returns `deleted=False`. |

All public writes validate fields, required values, types, links, and table constraints. Use bound values and one transaction. Invalid input or database failure raises `HistoryError`. Update and Delete require a clear direct user request; do not ask for a second confirmation. Transaction updates cannot change `id` or `supporting_record`; they set `user_comment` to the supplied text or `Changed by user` and leave source evidence unchanged.

#### Read contract and flow

Each Read function has the same arguments and result type, and fixes the table in code:

```python
read_account(
    where_clause: str | None = None,
    parameters: Sequence[object] = (),
    selected_columns: Sequence[str] | None = None,
    group_by: Sequence[str] | None = None,
    history_directory: Path | None = None,
) -> list[dict[str, object]]
```

The other functions are `read_file`, `read_statement`, `read_statement_record`, and `read_transaction`. Each calls `_read_table_rows` with its fixed table definition.

```mermaid
flowchart TD
    Call[Per-table Read function] --> Validate[Check filter, columns and groups]
    Validate --> Open[Open database read-only]
    Open --> Permit[Authorizer permits the fixed table only]
    Permit --> Query[Run one SELECT with bound values]
    Query --> Return[Return rows, groups or summaries]
```

| Input | Contract |
|---|---|
| `where_clause` | Optional text after `WHERE`; use `?` placeholders. Empty means all rows from the fixed table. No full SQL, semicolons, or comments. |
| `parameters` | Values for placeholders, in order. Keep values out of error text. |
| `selected_columns` | Table fields or `COUNT(*)`, `COUNT(field)`, `SUM(field)`, `AVG(field)`, `MIN(field)`, `MAX(field)`. A simple unique alias is allowed. |
| `group_by` | Fields from the fixed table. Group fields must be selected. Selected raw fields must be grouped. Do not mix raw fields and summaries without grouping. |
| Money summaries | Group by `currency` when summarizing transaction or statement-record amounts. |
| Limits | One top-level `SELECT`; no nested SELECT, other table, write, schema change, pragma, attached database, or extension load. Return all matching results; no limit is approved. |

Keep the authorizer active while the query runs. Before opening the read-only connection, perform the approved schema check; only add `transactions.user_comment` when absent.

#### Setup states and error paths

```mermaid
stateDiagram-v2
    [*] --> Check
    Check --> Ready: all tables exist and schema is compatible
    Check --> Ask: tables are missing
    Ask --> CreateMissing: user chooses to create missing tables
    Ask --> OtherDatabase: user chooses another database
    CreateMissing --> Ready: setup succeeds
    Ready --> SavePath: update settings
    SavePath --> Selected: settings write succeeds
    SavePath --> Error: settings write fails; old path stays
```

- `SetupResult` fields: `status` (`ready`, `needs_choice`, or `use_another_database`), `history_directory`, `missing_tables`, and a clear `message`.
- Preserve all settings except the selected `history_directory`. Store its resolved absolute path. Write settings through a temporary file, then replace the settings file after a complete write.
- If database setup succeeds but settings fail, keep the database and prior setting; report that the history is not selected.
- Add only missing tables after the user chooses. Add only the approved `transactions.user_comment` column to an existing compatible schema.

#### Table links and delete flow

```mermaid
flowchart TD
    accounts --> statements
    files --> statements
    statements --> statement_records
    statement_records --> transactions
```

Delete children first in one transaction. Deleting a source record deletes its child transaction. Deleting a transaction keeps its source record and clears `transaction_id`. Keep other parent rows unless the user directly deletes them. Delete a file row only when requested; never delete its managed file from disk.

#### Import behavior

- `save_account` uses a private account upsert helper; it does not call the public Create function.
- `save_statement` passes its active connection to shared helpers so file, statement, source-record, and transaction writes remain one transaction.
- Preserve current hash checks, duplicate-period checks, validation, retry behavior, amount/date handling, and balance reconciliation.
- Create a source record with no transaction link; create its transaction; then set the source record link, all in the same transaction. Imported `user_comment` is `NULL`.

#### Approval

Solution design revision 5 was approved as `APR-DB-DES-005` on 2026-11-14. The design uses the approved requirements and architecture recorded above.

## Iteration plan revision 1 proposal

Plan ID: `DB-IT-001`. Approved as `APR-DB-IT-001` on 2026-11-14.

| Step | Files | Work | Depends on |
|---|---|---|---|
| 1. Database functions | `skills/banking-financial-history/scripts/bank_history.py` | Add setup, settings, schema checks, per-table CRUD, safe Read wrappers and shared helpers. Route imports through helpers. Keep current import behavior. | — |
| 2. Skill workflow | `skills/banking-financial-history/SKILL.md` | Document setup choices, function mapping, Read inputs, user intent, and errors. | Step 1 |

These are the only planned file changes. Do not change tests, installers, or `tools/database.py`. Do not use a live financial database. This plan does not add or run tests. A later testing stage needs separate approval.

**Main risks:** financial data changes, linked-row deletion, and unsafe Read input. Keep writes atomic, use fixed table definitions and bound values, and restrict reads to one table.

**Status:** approved as `APR-DB-IT-001`. Coding has not started. Approval of the plan does not approve the coding stage.

## Coding stage

Approved as `APR-DB-CODE-001` on 2026-11-15. The approved requirements, architecture, design, and iteration plan are the basis for this work.

| File | Planned changes |
|---|---|
| `skills/banking-financial-history/scripts/bank_history.py` | Add setup/config and schema checks; fixed table definitions; per-table Create, Read, Update, and Delete functions; shared validation, connection, transaction, and query helpers; safe selected-table Read checks; child-first delete handling. Refactor import writes through shared helpers while preserving current validation and results. |
| `skills/banking-financial-history/SKILL.md` | Explain database setup choices, settings updates, function names, Read inputs, user-request rules for Update/Delete, and error handling. |

**Checks:** review the source diff and run `git diff --check`. Do not add or run tests in this stage. Testing needs separate approval.

**Risks:** data loss from a bad delete or partial import, changing the selected history after a setup error, and unsafe Read input. Use one transaction for each write, preserve source evidence and old settings on failure, and limit each Read function to its fixed table.

**Result:** implemented the approved changes in both files. The source diff stayed within scope. `git diff --check` passed. No test files changed.

## Testing results

| Check | Result |
|---|---|
| One-off Python checks with temporary SQLite databases (Python 3.14.4) | Passed setup choices, settings preservation, legacy `user_comment` migration, all five CRUD paths, Read filters and summaries, unsafe/cross-table filter rejection, linked deletes, and account/statement import behavior. |
| `pytest -q tests/bank_statement_ingestion/test_statement_upload.py` | 12 passed; 12 subtests passed. |
| `git diff --check` | Passed. |

The repository tests ran with pytest 9.0.2. The checks covered DBR-001–DBR-009 setup, CRUD, and import behavior; DBR-010 delete links; and DBR-012–DBR-013 Read behavior. The checks used temporary data only. No real financial history was used. The one-off checks were not saved as test files. These checks were run by the main chat and are not independent reviews.
