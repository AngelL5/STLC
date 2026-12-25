# FIX — Final RTM clarity: misleading Clarification Outcome + no explanation in the file

## Symptom (reported)

Doubt about the final RTM generation: the file "is not clear". Reproduced on
the completed project `Default__CLaims_12`:

- The clarification log **was** uploaded with all 14 answers filled
  (Expected Response = `N/A`).
- The final RTM still showed **`Open: 0 of 1 answered`** on every row — which
  reads as "nobody answered anything", contradicting the filled log.

## Root cause

`src/stlc_agent/analysis/traceability.py` → `clarification_outcome_for_req()`
counted only **resolved** items (answer present **AND** Status ∈ closed values:
`answered / closed / resolved / completed / clarified / approved`). The wording
then printed that resolved count as the *answered* count:

- Answers present, Status still `Open` (the value the agent itself writes by
  default) → resolved = 0 → "Open: **0** of 1 answered" — false and confusing.
- Nothing anywhere in the RTM explained the rule, the column vocabularies
  (Numbering Validation, Level, Feasibility, Testability, Review Status), or
  that a human must set **Status** to a closed value for resolution.

## Fix

### 1. Truthful three-state wording (`traceability.py`)

`clarification_outcome_for_req()` now reports the states distinctly:

| Value | Meaning |
|---|---|
| `-` | no clarification touches this requirement |
| `Resolved (n/n)` | all linked questions answered AND Status closed |
| `Answered — closure pending (n/n)` | answers exist but Status is still `Open` — set Status in the log to close |
| `Open (x/n answered)` | answers still missing |

The resolution rule itself is unchanged (hard rule: an answer alone is not a
resolution — Status is a human-only field the pipeline never writes).

### 2. `_Legend` sheet in every Baseline RTM (`rtm_report.py`)

`save()` now appends a `_Legend` sheet (wrapped text, frozen header)
explaining every column: REQ ID, Source Req ID, the three Numbering Validation
states, Levels, traceability columns, Clarification IDs, the full
Clarification Outcome vocabulary above, Feasibility Verdict, Testability, and
Review Status (why it stays `PENDING HUMAN REVIEW` until sign-off, and what
`CONSOLIDATED INTO … (HUMAN SET)` means). The markdown copy (`rtm.md`) carries
the same vocabulary in its header.

### 3. README guidance (`README_WEBAPP.md` §7, §9)

Filling instructions now state the rule explicitly, and the approval section
points to the `_Legend` sheet.

## Verification

- `tests/test_rtm_traceability.py` — 5 new tests: the three outcome states +
  `-`, and the `_Legend` sheet presence/content. Full suite **292 tests, OK**.
- Demo on the real `CLaims_12` Run 2 data (temp folder, project untouched):
  outcome column now reads `Answered — closure pending (1/1)` ×12,
  `(2/2)` ×7, `(3/3)` ×1 — exactly what happened (answers in, Status `Open`).
  Setting Status to `Answered`/`Closed` in the log flips these to
  `Resolved (n/n)` on the next Run 2.
- Server restarted; every new run (Run 1 draft and Run 2 final) now emits the
  RTM with the legend sheet and the corrected wording.

## Note

The `Default__PF_Context_Verify` verification project was removed from the
workspace during this session (not by the pipeline — no code path deletes
projects); its evidence lives in `CONTEXT_FILE_SUPPORT.md` and the test suite.

## Follow-up (same day, at user request): columns hidden

`Source Req ID`, `Numbering Validation` and `Page` are no longer shown in the
Baseline RTM (template + renderer updated; the RTM now has 11 columns). The
verification itself is unchanged and keeps running internally: source numbers
and numbering states stay on the requirement records in `requirements.json`,
and a numbering MISMATCH still raises a clarification item in the log. The
`_Legend` sheet no longer documents the hidden columns. Suite: 292 tests OK.
