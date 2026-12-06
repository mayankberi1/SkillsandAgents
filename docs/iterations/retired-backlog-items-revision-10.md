# Retired backlog items — queue revision 14

Date: 2026-11-15  
Approval: user approved the backlog review and retirements in the main chat. The user later retired BL-010, BL-006 and BL-007 on 2026-11-15.  
Reason: the user tested the financial-history skill and found that the LLM can answer analysis questions from the saved SQLite data. Keep these capabilities in the skill workflow; do not plan separate analysis code or saved findings now.

These item IDs stay retired and must not be reused. Their approved scope text is kept below as history. The current `banking-financial-history/SKILL.md` remains the source for on-demand analysis rules. Persistent findings, goals, budgets, report history, or transfer links need a new request.

Retired IDs: BL-002, BL-003, BL-004, BL-005, BL-006, BL-007, BL-008, BL-010, BL-011, BL-012, BL-013, BL-014.

### BL-007 — Banker subagent and executive review

- Scope revisions 1–4: add a Banker subagent to gather missing inputs, use ingestion and analysis skills, report available findings and gaps, and return an executive summary with suggested actions from a separate context. Do not take financial actions or run schedules.
- Retirement: on 2026-11-15, the user decided that the separate feature was not required and approved closing requirements proposal BKR-REQ-001. The current financial-history skill already covers the useful analysis and gap checks. No extra skill instructions or separate agent are planned. Do not reuse this ID.

### BL-006 — Personal finance analysis and detailed reporting

- Scope revision 4: use `banking-financial-history/SKILL.md` and existing database Read functions for on-demand analysis and reports. Do not add a Python analysis engine or save analysis results, budgets, goals or report versions. State periods, currencies, gaps, evidence and assumptions. Create files only on request. Do not edit transactions or promise alerts.
- Retirement: on 2026-11-15, the user chose to keep the current skill and retire BL-006 as a separate item. No skill or Python change was needed. Do not reuse this ID.

### BL-010 — Consolidated account/card analysis and transfer matching

- Scope revision 1: compare supplied accounts within each currency; group cards by credit account when evidence supports the link; identify transfer, repayment, refund and reversal candidates; keep uncertain cases visible; do not merge or delete original transactions.
- Scope revision 2: use the financial-history skill and existing Read functions. Do not edit transactions, save match links, add tables, or add Python matching code unless later checks show a clear gap. This scope was approved as part of APR-BANK-REVIEW-001.
- Retirement: on 2026-11-15, the user said the whole feature had no separate value and approved retirement. Keep the existing account, currency, transfer and card-payment guidance in `banking-financial-history/SKILL.md`. Do not add dedicated implementation for BL-010.
- Queue revision 11 removes BL-010 as a separate feature and removes it as a dependency of BL-006. Do not reuse this ID.

### BL-002 — Duplicate transaction review

- Problem: repeat imports, overlapping statements and legitimately similar purchases can resemble duplicate charging.
- Intended outcome/scope: candidate groups with reasons and source evidence; distinguish repeat imports from possible repeated charges. Account for same-value purchases, refunds/reversals and pending/posted transitions where present. Preserve original records and uncertainty; do not silently delete or declare charges erroneous.
- Scope revision 2 extension: retain findings and user review decisions across monthly updates. New or corrected evidence may reopen a finding with an explanation; keep account/currency context and originals.
- Scope revision 3: consume BL-010 account/card and consolidation distinctions to avoid mistaking multiple representations of one account's activity for repeated charges. BL-010 owns transfer/economic classification; this item owns repeated-charge review. Dependencies updated in current table.
- Rationale/evidence: E2 documents duplicate-data causes and transaction-state changes. Inference: amount/date matches alone cannot prove duplicate charges.
- Open questions: representative ambiguous examples during later requirements; output now selected in BL-006.
- Dependencies: BL-001, BL-010. Direct-request reference: user `/backlog` and later consolidation request, 2026-10-24. Scope approval: APR-BANK-008 (2026-10-26).
- Lifecycle records: shared discovery plans linked under BL-001. Completion evidence: none.

### BL-003 — Unusual transaction review

- Problem: unexpected charges can be hard to spot in transaction history.
- Intended outcome/scope: explainable review candidates for unusual amounts, unfamiliar merchants, unexpected fees and changes relative to available history. State comparison period and limited-history caveats; present review flags, not confirmed fraud.
- Scope revision 2 extension: use retained history as the baseline, distinguish new flags from reviewed findings, and disclose insufficient history. Refresh findings when corrected evidence changes the conclusion.
- Rationale/evidence: E1 supports reviewing unknown charges. Specific anomaly signals are proposed heuristics, not validated detection performance.
- Open questions: sensitivity and minimum history to resolve during requirements; output preference.
- Dependencies: BL-001. Direct-request reference: user `/backlog`, 2026-10-24. Scope approval: APR-BANK-008 (2026-10-26).
- Lifecycle records: shared discovery plans linked under BL-001. Completion evidence: none.

### BL-004 — Recurring transaction analysis

- Problem: subscriptions, bills and recurring income are obscured by variable names, amounts and timing.
- Intended outcome/scope: identify likely recurring income, bills and subscriptions with observed transactions, estimated cadence, amount changes and confidence explanations. Handle variable amounts/cadences; distinguish observations from estimated future dates.
- Scope revision 2 extension: refresh recurring groups monthly, highlight price changes and newly recurring items, and flag possible missing payments with explicit uncertainty about incomplete coverage or cancellations. Recurring-cost annual estimates are optional and must state assumptions (E1).
- Scope revision 3 supersedes dedicated price-change ownership: own recurring detection, cadence and expected-payment signals, refreshed on new data regardless of statement frequency. BL-012 separately owns recurring price-change/annualised analysis. This avoids duplicate backlog scope.
- Rationale/evidence: E1 recommends accounting for periodic bills and reviewing unused subscriptions. No automatic cancellation or payment action proposed.
- Open questions: representative variable/cadence cases during requirements. Forecast need and report preference confirmed.
- Dependencies: BL-001. Direct-request reference: user `/backlog`, 2026-10-24. Scope approval: APR-BANK-008 (2026-10-26).
- Lifecycle records: shared discovery plans linked under BL-001. Completion evidence: none.

### BL-005 — Spending and cash-flow analysis

- Problem: transfers, refunds and credit-card repayments can distort spending totals across accounts.
- Intended outcome/scope: spending by category, merchant and period, with editable categorisation and traceable totals. Separate income, transfers, credit-card repayments, refunds and spending; expose uncertain matching. Report incomplete periods and uncategorised transactions. Keep currencies separate, without exchange-rate conversion.
- Scope revision 2 extension: update monthly and comparable historical summaries; retain category corrections. Include fee/interest totals and changes where identifiable (E5). Report unmatched transfers and coverage gaps; compare like periods or disclose differences.
- Scope revision 3: consume BL-009 tags and BL-010 consolidation/transfer classifications for core spending/cash-flow summaries. Dedicated fee/interest analysis belongs to BL-011, budget comparison to BL-014; underlying transactions remain in complete totals. Transfers/repayments affect account cash flow without duplicating household spending. Unresolved tags or transfer candidates remain visible rather than blocking the report.
- Rationale/evidence: E1 supports categorising spending. Cross-account double-counting controls are a proposed product requirement, not an existing demonstrated capability.
- Open questions: category preferences during requirements. Report output selected in BL-006.
- Dependencies: BL-001, BL-009, BL-010. Direct-request reference: user `/backlog`, 2026-10-24, personal-account/currency answer and latest tagging/consolidation decisions. Scope approval: APR-BANK-008 (2026-10-26).
- Lifecycle records: shared discovery plans linked under BL-001. Completion evidence: none.

### BL-008 — Cash-balance forecasting and shortfall warnings

- Problem: historic reports do not show whether payment timing could cause an upcoming shortfall in the account funding a payment.
- Intended outcome/scope revision 1: Python-backed analysis projects cash balances per funding account over an adjustable horizon, using a dated balance and expected income, mortgage payments, bills, subscriptions, card repayments, transfers and any explicit ordinary-spending allowance. Use history-based estimates and user-confirmed commitments with labelled dates, amounts and assumptions. Show first projected negative date, lowest projected balance, contributing payments and uncertainty; positive funds elsewhere must not hide an account-specific shortfall.
- Scope revision 2: default to a user-adjustable 30-day outlook. Show forecast start/end dates and starting balance as-of date; an older statement balance is not made current by this horizon. Reference: user horizon confirmation, 2026-10-24; batch/context discovery plan linked under BL-001.
- Scope revision 3: require a user-set safety buffer per funding account in its currency. Report below-buffer and below-zero crossings separately. Never invent a threshold. If absent, request the buffer and mark buffer assessment unavailable while continuing negative-balance analysis. Consume BL-010 transfer/account distinctions. Reference: user's option 3C and consolidation decision, 2026-10-24; tagging discovery plan under BL-001.
- Balance semantics: identify whether the starting value is statement closing, current/ledger or available balance and its as-of date. Request a fresher balance if needed; old closing balances are not current funds. Avoid counting pending payments already reflected in the starting balance, or show scenarios when uncertain. Reconcile overlapping recurring/mortgage/bill candidates so one obligation appears once. Card purchases affect debt; bank repayments affect cash. Internal transfers/card repayments are cash movements without being additional consolidated spending.
- Forecast scenarios: baseline and cautious scenarios may vary income/payment timing or variable bills. Unknown same-day posting order cannot establish precise intraday safety. Carry missing-range/account warnings, limited history, unseen commitments and stale balances into the result. Immediate analysis remains the default; if no defensible starting balance exists, return the available descriptive analysis and state that a numeric balance projection is unavailable pending input. A positive projected balance means no shortfall under stated assumptions, not guaranteed safety.
- Warning output: a prominent account-specific warning during a user-invoked review or data refresh, with drivers and suggested checks. BL-006 includes detailed forecast results; BL-007 synthesises warnings/actions. No background monitoring, scheduled notifications or automatic transfers/payment changes are included.
- Rationale/evidence: direct user forecast/alarm request, 2026-10-24; E8 supports timed cash-flow projections, E9 supports timing-shortfall context and E10 informs balance distinctions. Proposed capability within the analysis skill, not necessarily another skill.
- Dependencies: BL-001, BL-004, BL-010. Open inputs: actual per-account buffers and commitments during use. Required buffers and adjustable 30-day default are confirmed. Scope approval APR-BANK-008; status Ready; stage discovery (closed).
- Lifecycle records: [Forecast Product Owner plan](iterations/balance-forecast-discovery-product-owner-plan.md), [Coordinator plan](iterations/bank-statement-discovery-coordinator-plan.md). Completion evidence: none.

### BL-011 — Fee and interest analysis

- Problem/outcome: separately explain identifiable bank/card fees, interest charged/earned and changes, with source evidence and uncertain classifications. No inferred effective rates without adequate balances/terms. Underlying rows remain in core financial totals; this item owns the dedicated analysis.
- Evidence/rationale: user asks extras split; E5/E7 support review of interest/fees.
- Open questions: which fee/interest groupings to emphasise; optional feature selection.

### BL-012 — Recurring price-change analysis

- Problem/outcome: compare like recurring payments and explain changed amounts, with annualised scenarios only when assumptions are explicit. Variable usage or changed frequency is not automatically a price rise. BL-004 owns recurrence detection; this item owns comparative price-change interpretation.
- Evidence/rationale: user asks extras split; E1 supports recurring-cost review.
- Open questions: sufficient evidence for a like-for-like price comparison; optional feature selection.

### BL-013 — Savings-goal tracking

- Problem/outcome: compare user-entered targets/dates with selected account balances, distinguishing deposits/transfers, interest and balance growth. Moving money between owned accounts does not create external income or household savings. No invented targets.
- Evidence/rationale: user asks extras split; E6 supports savings goals/progress.
- Open questions: target, selected accounts and dates provided during use; optional feature selection.

### BL-014 — Personal spending-budget comparison

- Problem/outcome: compare user-set category/period budgets with classified spending, showing uncategorised activity and incomplete coverage. Do not invent personal budgets. Keep budgets distinct from mortgage/bill commitments and account safety buffers.
- Evidence/rationale: separately tracked option requested by user; product inference extending E1 spending categories, not a demonstrated accuracy claim.
- Open questions: category/period budget inputs and optional feature selection.

## Superseded scopes

The following BL-006 and BL-010 text records their approved scopes before the changes in queue revision 10. The current scopes are in the product backlog.

### BL-006 — Personal finance analysis and detailed reporting

- Problem: monthly top-ups need one understandable review of changes across accounts rather than disconnected analyses or repeatedly rebuilt history.
- Intended outcome/scope revision 1: one skill orchestrates the preceding skills when statements are added, then saves a refreshed plain-language report and report history. Explain where money went, what changed and what needs review. Include covered accounts/periods, balance as-of dates, missing inputs, source evidence and material corrections; distinguish revised reports from earlier versions. Show deposit-balance and credit-card debt trends when supported. Report format remains open; an Excel companion is proposed, not confirmed.
- Scope revision 2 supersedes the earlier orchestration boundary: a separate analysis/report skill uses accompanying Python scripts for repeatable calculations and traceable findings across BL-002–BL-005, then produces detailed reports and saved report versions. Reuse existing document skills as appropriate. Reports may cover a chosen month or other horizon regardless of input statement frequency; identify coverage limitations and qualify affected comparisons. Banker (BL-007) owns conversational coordination and executive synthesis. Proposed grouping is two skills plus Banker; backlog capabilities need not map one-to-one to skills. No script interface or storage architecture selected.
- Scope revision 3: produce the selected detailed report with consolidated household/account/card views and drilldowns supported by evidence; Banker supplies the executive summary. Python performs repeatable calculations; reuse document skills for presentation. Excel is an optional future review/export format, not required output or the chosen storage method. Consume BL-008 forecast results and enabled BL-011–BL-014 extras without making extras report prerequisites. Tagging is now a separate skill (BL-009), superseding the two-skill grouping.
- Scope split: BL-011 fee/interest, BL-012 recurring price changes, BL-013 savings goals and BL-014 budgets are separately selectable. Report may show statement-supplied card due dates/minimum payments and BL-008 upcoming-bill projections, never guaranteeing affordability/current funds.
- Rationale/evidence: user explicitly requested monthly top-ups and updated ordinary-person reports. E1/E5–E7 support the proposed review menu; stored report lineage supports explainability after corrections.
- Open questions: final detailed-report file format; individually selected extras; history location and original retention. Executive summary plus detailed report is confirmed.
- Dependencies: BL-002, BL-003, BL-004, BL-005, BL-008. Direct-request reference: user persistence/report expansion and latest report/consolidation decisions, 2026-10-24. Scope approval: APR-BANK-008 (2026-10-26).
- Lifecycle records: [Monthly Product Owner plan](iterations/bank-statement-monthly-discovery-product-owner-plan.md), [Coordinator plan](iterations/bank-statement-discovery-coordinator-plan.md). Completion evidence: none.

For BL-001–BL-005, scope revision 2 additionally references the user monthly persistence/report expansion on 2026-10-24 and the monthly Product Owner plan above. Original request references remain intact. No prior scopes were approved.

### BL-010 — Consolidated account/card analysis and transfer matching

- Problem: several accounts/cards and two sides of a transfer can inflate spending, balances or liabilities.
- Outcome/scope: consolidate supplied accounts within each currency, retaining account views. Several cards can be instruments on one credit account; count debt/balance/coverage once and offer per-card breakdown only when evidence supports it. Match transfers and card repayments using traceable candidate links; retain unmatched or ambiguous cases and do not match solely on equal amounts. Distinguish refunds/reversals from income and link to spending where identifiable. No silent merging or deletion of original transactions.
- Ownership: consolidated economic classification here; duplicate-charge review in BL-002; spending in BL-005; future cash movement in BL-008. Transfers and card repayments affect account cash flow but not household spending twice.
- Evidence/rationale: direct user consolidation request; E13 illustrates linked additional cards, E2 informs ambiguous representations.
- Open questions: account ownership/linkage and cross-account examples during requirements; partial coverage can leave one transfer side unmatched.
