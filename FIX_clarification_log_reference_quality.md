# FIX / Upgrade — Clarification Log matches reference output quality

**Date:** 2026-12-06
**Scope:** STLC AI Agent — Run 1/Run 2 deliverable `Requirement Clarification Log.xlsx`
**Trigger:** Reference file `clarification_log_brd_1 (1).xlsx` shown by user; generated output had to match its quality.

## Problem

1. **Question cell polluted with analysis narration** — `reports/clarification_log.py` prepended
   `item.description` into the question column, producing rows like
   *"Traceability observation — … Fuzzy duplicate (87% similar): '…' vs '…'. Are these the same requirement? Record the surviving ID via consolidated_into."*
2. **No Question ID column** — reference uses stable IDs (`CQ-1-1`, `CQ-1-2`, …).
3. **No follow-up tracking columns** — reference tracks Resolution Status / Remaining Gap / Follow-up Question.
4. **Jargon in generated questions** — "consolidated_into", "requirements.json" are tool mechanics, not BA-facing language.
5. **Asked On was date-only** — reference carries a full timestamp.

## Changes

| File | Change |
|---|---|
| `templates/clarification_log_template.json` | 15 → 19 columns (added Question ID, Resolution Status, Remaining Gap, Follow-up Question; renamed `Question / Doubt for BA` → **Queries**, `Answer (from BA / Client)` → **Expected Response (BA/Client)**; Run kept last) |
| `src/stlc_agent/reports/clarification_log.py` | Removed description-prepend (Queries = crisp question only); `CQ-{run_number}-{seq}` IDs; 19-cell rows; `run_number` threaded through `save()`/`render_markdown()`; timestamp fallback `%Y-%m-%d %H:%M:%S` |
| `src/stlc_agent/webapp/engine.py` | Run 1 + Run 2 `asked_on` now full timestamp |
| `src/stlc_agent/webapp/clarification_io.py` | Upload parser reads columns **by header name** (`dict(zip(expected_headers, values))`) instead of positional indices — renames can no longer silently break validation |
| `src/stlc_agent/analysis/local_analyzer.py` | Fuzzy-duplicate question rewritten: names both REQ IDs, plain business language |
| `src/stlc_agent/analysis/quality_checker.py` | Exact-duplicate question rewritten; consolidation mechanics (`consolidated_into`) moved to description |
| `src/stlc_agent/review/approval_gate.py` | Checklist references `Expected Response (BA/Client)` column |
| `README_WEBAPP.md` | 19-column layout documented + old-log re-upload note |
| Tests (6 files) | Index shifts, 19-cell fixtures, new wording asserts |

## Hard rules preserved

- Expected Response cells still `[PENDING HUMAN ANSWER]`, Status `Open`, Answered By/On blank — **no code path fills human columns**.
- Question IDs are generated, never invented content; questions still derive only from analyzed documents.

## Verification

- `python -m unittest discover -s tests` → **255 tests, OK** (1 pre-existing skip).
- Re-rendered the real `Default/Demo` Run 1 data through the new writer: 19 headers, `CQ-1-1…CQ-1-5`, full timestamps, pending answers, Queries narration-free.
- Webapp restarted on http://localhost:8000 — new downloads use the new layout.

## Known behavior change (accepted)

Logs downloaded **before** this change (15 columns) fail re-upload validation (exact header match, by design) — regenerate via Run 1.
