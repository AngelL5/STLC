# FIX — 'section top of document' in the Clarification Log (docx traceability)

**Date:** 2026-12-06
**Symptom:** `Requirement Clarification Log (4).xlsx` showed
`HCL brd.docx, section 'top of document'` on every row — not human-readable,
and useless for tracing a requirement back to its BRD section.

## Root cause

`src/stlc_agent/readers/docx_reader.py` recognized headings **only** by Word
paragraph style (`Heading N`). Real BRDs frequently never apply heading styles:
`HCL brd.docx` styles every paragraph as `Normal` and marks headings merely as
**bold text** — so the reader never updated `current_section` and the entire
document was attributed to `'top of document'`.

## Fix

`docx_reader.py` — heading detection extended (backward compatible):
1. Word `Heading N` styles still recognized.
2. A short (≤100 chars), **fully bold** paragraph is now treated as a heading —
   the convention the BRD actually uses ("1. Executive Summary", "In Scope:", …).
3. Table-of-contents entries (dot-leader lines like
   `"2. Business Objectives................ 4"`) are skipped entirely — they are
   navigation boilerplate, not content (mirrors extraction prompt rule 5).
4. Long bold paragraphs and mixed bold/normal runs stay body text (no false
   headings from emphasized sentences).

## Verified

- Reading `Projects/Default/app/input/documents/HCL brd.docx` now yields real
  sections: `1. Executive Summary`, `2. Business Objectives`, `In Scope:`,
  `Out of Scope:`, `5. Non-Functional Requirements`, `6. Assumptions`, …
  `'top of document'` remains only for the cover page (correct).
- New regression tests: `tests/test_docx_reader_sections.py` (4 tests).
- Full suite: **260 tests OK**.

## Effect on future runs

Run 1 logs will show e.g. `HCL brd.docx, section '2. Business Objectives'` in
**Source Document & Section**, and requirement extraction receives properly
sectioned text. Existing already-generated logs are unchanged — re-run Run 1
to regenerate.
