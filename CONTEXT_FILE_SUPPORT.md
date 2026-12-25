# Agent Context File Support

## What changed

The webapp now accepts an optional **context file** per project. The project team
writes it (background, tester focus areas, known gaps, glossary); the agent reads
it before raising clarification questions so it does **not blindly ask
everything**:

- Questions the context already answers are **not raised**.
- Questions concentrate on the context's *tester focus areas* and *known gaps*,
  grounded in the actual requirement statements.
- The context file is **never** treated as a requirements source, never
  extracted, and never cited in `source_document`.

The **Requirement (short)** column of the clarification log was also rewritten
so every value is a **complete short sentence** (never a mid-flow truncation):
- Boilerplate openers ("The system must…", "The PF Agent shall…", any leading
  actor + shall/must/will/should) are stripped; "shall not" statements are kept
  whole (stripping them would leave a verbless fragment).
- A leading "Where/When/If…" condition is dropped when the main clause that
  follows a comma starts with an actor + verb — even when the condition itself
  contains commas ("Where a query requires manual review, approval,
  verification or action, the PF Agent shall…").
- Statements that fit within 110 characters are kept whole; longer ones are cut
  at the furthest clause boundary (comma / "and" / "or") that fits, so the
  value always ends at a natural break — no ellipsis, no dangling "and/or".

## How it works

| Layer | File | Change |
|---|---|---|
| Storage | `src/stlc_agent/webapp/storage.py` | New `context` document category (own `input/context/` folder); `context_documents()` accessor; `source_documents()` deliberately excludes it |
| Engine | `src/stlc_agent/webapp/engine.py` | `_load_context_text()` reads context docs (docx/pdf/md/xlsx…), keeps section headings, truncates at 20 000 chars, logs honest warnings on read failure; passed to quality analysis in Run 1 and Run 2 |
| Prompt | `prompts/quality_analysis.md` | Context-file rules: trusted background only; "Do NOT ask what the context file already answers"; prioritize its focus areas |
| Quality | `src/stlc_agent/analysis/quality_checker.py` | `check(..., context_text=…)` injects a `<<<CONTEXT … CONTEXT>>>` block into the analysis prompt |
| Report | `src/stlc_agent/reports/clarification_log.py` | Crisp `_requirement_short()` — actor-prefix stripping (exact list + generic regex), 60-char word-boundary cap |
| UI | `frontend/src/pages/RequirementAnalysis.jsx` | "Agent Context File (optional)" uploader + file table in the Documents stage; context files are excluded from the mandatory-docs gate |

## Live verification (project `Default__PF_Context_Verify`)

Inputs: `PF KnowledgeBasedFAQs_UserStoriesV1.0.docx` (BRD) +
`PF_Agent_Context_File (1).docx` (context). Run 1 completed in ~70 s and produced
**19 targeted questions** — roughly one per context focus area instead of a
blind checklist dump:

| Context focus area (section 6/7) | Question raised |
|---|---|
| Non-PF / mixed-intent queries | CQ-1-1 (out-of-scope message vs attempted classification) |
| Employees outside Superannuation applicability | CQ-1-7, CQ-1-11 (country/band detection, exact message) |
| Exact wording of predefined messages | CQ-1-12, CQ-1-16 (governing REQ among REQ040/045/047) |
| KB API failure / empty / partial / conflicting | CQ-1-5 (retry vs ticket prompt vs error) |
| Refusal wording for prohibited actions | CQ-1-3 |
| Ticket-status boundary vs process guidance | CQ-1-17 (REQ014 vs REQ025 boundary) |
| Manual intervention scenarios | CQ-1-2 |
| Sample prompts / accuracy criterion | CQ-1-14 |
| Non-functional needs | CQ-1-4 |
| KB ownership / outdated content | CQ-1-8 |
| "Other related process queries" undefined | CQ-1-10 |
| JD acceptance criteria gap | CQ-1-9 |

No question asked anything the context file itself answers (four intents,
transaction prohibition, KB-only sourcing). Questions cross-reference REQ ids
and include candidate examples in parentheses, matching the reference style.

Requirement (short) samples after the fix (complete sentences, all 47
requirements verified): `Identify the applicable intent from an employee query
related to UAN, Superannuation, Joint Declaration`, `Provide UAN-related
information including creation process, generation details`, `Search the
approved KB/FAQ, SOP or process documentation for the relevant information`,
`Ticket status enquiry, tracking, and resolution management are not supported
by the agent`.

## Tests

`tests/webapp/test_context_file.py` (11 tests): context stored under
`input/context/` and never returned by `source_documents()`; context-only
project has no sources; quality prompt contains the `<<<CONTEXT` block with
headings while extraction never sees it; no-context runs have no injected block;
complete-sentence short-column behaviour (prefix strip, actor-regex strip,
clause-boundary cut without ellipsis, subordinate-clause drop with internal
commas, "shall not" kept whole, `-` for unknown reqs).

Full suite: **287 tests, OK** (offline — no tokens spent).

## Using it

1. Create/open a project → Documents stage.
2. Upload the BRD as usual.
3. Upload the context file in the **Agent Context File (optional)** box.
4. Submit Run 1. The engine log line `agent context file active (N chars)`
   confirms the context reached the analysis.
