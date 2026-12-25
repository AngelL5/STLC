# FIX — Run 1 took ~4 minutes + duplicate rows in the Clarification Log

**Date:** 2026-12-07
**Symptom (project `Default__Apex123`, `PHASE2_BRD_Apex.pdf`, 125 requirements):**
- Run 1 wall time **3 min 56 s**.
- The log contained **4 identical rows**: "A candidate requirement from
  'PHASE2_BRD_Apex.pdf' was dropped because its source quote could not be
  verified…" — one per dropped candidate, no distinguishing information.

## Root causes

1. **Duplicates:** `QualityChecker` appended one clarification per dropped
   extraction candidate. Honest-failure reporting is required (CLAUDE.md rule 5),
   but per-candidate rows are near-identical noise.
2. **Slow:** the batched AI stages ran their model calls **sequentially**:
   - FeasibilityAssessor: 125 reqs / batch 40 → 4 calls, one after another
     (even though it already ran in parallel with QualityChecker, its 4-call
     tail extended the stage).
   - TestabilityAssessor: same sequential 4-call pattern, a stage of its own.
   Extraction batching was already concurrent; the quality analysis is a single
   call by design (cross-requirement duplicate/conflict detection).

## Fixes

1. `src/stlc_agent/analysis/quality_checker.py` — dropped candidates now
   produce **ONE consolidated row**: "N extraction candidate(s) dropped —
   source quotes could not be verified: <up to 5 quotes>; and X more", with a
   single BA-facing question ("Which (if any) of these excluded statements
   should be restored as requirements after manual review?").
2. `src/stlc_agent/analysis/feasibility.py` + `testability.py` — batch model
   calls now run **concurrently** (`ThreadPoolExecutor`, ≤4 workers); results
   are assembled in batch order so IDs/verdict mapping is unchanged. Guard
   rails untouched (fabricated IDs rejected, honest defaults preserved).
3. `src/stlc_agent/webapp/engine.py` + `run_webapp.py` — per-stage elapsed-time
   INFO logs (extraction / quality & feasibility / testability) written to
   `logs/webapp_engine_<stamp>.log` so slow runs can be diagnosed.

## Verified

- Full suite: **273 tests OK** (new: multi-batch completeness for both
  assessors; N dropped candidates → exactly 1 row).
- Live re-run on the same `PHASE2_BRD_Apex.pdf` (project
  `Default__PerfVerify_Apex`): **2 min 33 s** (was 3 min 56 s, −35%); 29 items
  with **1** consolidated dropped-summary row (was 4 identical rows) and
  **0** near-identical question pairs (similarity ≥ 0.85).

## Notes

- Remaining wall time is dominated by the single quality-analysis call over
  all requirements (deliberate: cross-referencing quality bar) and model
  latency on the relay.
- AI-mode runs consume relay tokens (~10 calls for a 125-requirement BRD).
