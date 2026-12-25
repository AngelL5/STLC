# FIX — Clarification log gap analysis: actual vs expected output quality

**Date:** 2026-12-06
**Input BRD:** `HCL BD Prebilling Automation_BRDV1.0_Reviewed (1).docx`
**Expected:** `clarification_log_brd_1 (1).xlsx` · **Actual (before fix):** `Requirement Clarification Log (4).xlsx`

## Gap analysis

| Dimension | Expected (reference) | Actual (before) | Root cause |
|---|---|---|---|
| Engine | AI, content-aware | Offline rule engine | `config/settings.json` → `webapp.analysis_mode: "local"` |
| Items | 27, ~2 per requirement | 22, of which 15 pairwise duplicate noise | Local fuzzy-duplicate loop emitted one item per PAIR (6 similar statements → 15 pairs) |
| Question style | Anchored in document vocabulary, examples in parentheses, cross-references ("the 14 data sources in #6") | Generic templates ("Replace 'efficient'…") | Rule engine cannot read context |
| Tone | BA-facing | Tool instructions ("Split this statement… and re-submit", "Assign the official requirement ID") | Local question templates were tool-speak |
| Extraction | 13 coherent requirements | 29 fragments incl. "Requirement ID: FR-001" metadata lines | Local line-based extraction of an FR-block BRD |

## Backend changes

1. **`config/settings.json`** — `analysis_mode: "local" → "ai"` (decisive: enables the LLM path via the configured relay; `"local"` stays available for offline demos).
2. **`prompts/quality_analysis.md`** — new "Question style" section: anchor questions in the document's own vocabulary; include candidate examples in parentheses; cross-reference related requirements by req_id; phrase acceptance-criteria questions as a concrete choice; name the options when asking about exception paths.
3. **`prompts/extraction.md`** — new hard rule 7: in structured FR blocks ("FR-001: …", "Requirement ID:", "Description:", "Acceptance Criteria:", "Dependencies:"), extract only the substantive sentences — never the metadata/label lines as standalone requirements.
4. **`src/stlc_agent/analysis/local_analyzer.py`** —
   - fuzzy duplicates now clustered **transitively** (union-find): one clarification per similar-wording group naming all member IDs (15 noise rows → 1);
   - missing-ID and compound-statement questions reworded to BA-facing language.
5. **`tests/test_local_analyzer.py`** — new cluster test (3 similar statements → exactly 1 duplicate item naming all 3 IDs).

## Verification

- `python -m unittest discover -s tests` — full suite green.
- Live E2E on the Prebilling BRD through the webapp (AI mode) — compare the generated log against the reference coverage pattern.

## Notes

- AI mode consumes relay tokens per run (extraction + quality + feasibility).
- Model is switchable in `config/settings.json` (`model`).
- Hard rules unchanged: answers stay `[PENDING HUMAN ANSWER]`; nothing is merged/deleted automatically.
