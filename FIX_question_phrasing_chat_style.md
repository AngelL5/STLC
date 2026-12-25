# FIX — Chat-style questions ("Can you attach…") in the Clarification Log

**Date:** 2026-12-06
**Symptom:** `Requirement Clarification Log (7).xlsx` (project `Default__HCL2`)
contained bot-like Queries such as:

> "Can you attach the standardized format specification per source, and what
> should the system do with an empty or non-conforming input file?"
> "Can you list the 14 input data sources by name … ?"

"Can you attach / list / provide" is chatbot phrasing — an instruction to the
reader. A clarification log reviewed by BAs and clients must contain neutral
information questions, not requests.

## Root cause

Not a code template — the AI model (glm-4.5-air) drifted into chat phrasing on
its own. `prompts/quality_analysis.md` had style rules for anchoring, examples
and cross-references, but **no rule forbidding imperative/chat openers**, so
nothing corrected the drift.

## Fix

`prompts/quality_analysis.md` — new first rule in "Question style":

> **Neutral clarification questions only — never chat-style requests.** The
> question is written into a formal clarification log reviewed by BAs and
> clients; it is not a chat message and must not instruct the reader to do
> anything. Never open with or use "Can you attach…", "Can you list…",
> "Can you provide/share/specify/confirm…", "Please attach/provide/share…",
> "Kindly…". Ask for the information itself.

with explicit BAD/GOOD examples ("Can you attach the standardized format
specification per source?" → "What is the standardized format specification
per source (e.g., file layout, field list, validation rules)?").

Prompt-only change — prompts are re-read from disk on every run
(`webapp/engine.py`), so **no server restart is needed**.

## Verified

- Full suite: **260 tests OK**.
- Live E2E (project `Default__FixVerify_QuestionPhrasing`, same
  `HCL brd.docx`): **19 questions, 0 chat-style** (regex
  `can you|please|kindly|could you`, case-insensitive). The two offending
  questions now render as:
  - "What is the required output file specification (format, field list,
    layout, naming convention, encoding) and where is it delivered?"
  - "Which are the 14 input data sources by name (system, file type,
    delivery channel), and does 'all input tracks' mean exactly those 14?"
- Section traceability from the earlier fix confirmed in the same run
  (real headings: 'In Scope:', '2. Business Objectives',
  '5. Non-Functional Requirements', …).

## Notes

- AI-mode verification runs consume relay tokens (~3 calls per Run 1).
- Existing already-generated logs are unchanged — re-run Run 1 to regenerate.
