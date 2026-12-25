# STLC-AI-Agent — Ground Rules for Claude Code

## Scope
- ONLY STLC **Step 1 (Requirement Analysis)** is implemented in this repository.
- Do not implement other STLC phases (test design, test execution, reporting cycles, etc.).
- Do not generate test scenarios or test cases for the user's application. The `tests/` folder
  contains unit tests of the tool's own code only.

## Hard rules (behavior guarantees)
1. **No invention.** Requirements are extracted only from documents in `input_documents/`.
   Every extracted requirement must carry a `source_quote` that is verified against the source
   text; unverifiable candidates are dropped and reported, never kept.
2. **No invented clarification answers.** The Clarification Log contains questions only.
   Every answer field stays `[PENDING HUMAN ANSWER]` until a human fills it in.
3. **No automatic approval.** `signoff.md` is generated with blank decision fields.
   No code path in this repository may set `APPROVED`. Approval is a human edit only.
4. **Traceability everywhere.** Every requirement preserves source filename, page number
   (PDFs) and section heading (.docx/.md) wherever available.
5. **Honest failures.** Unreadable, corrupt, empty or unsupported documents are reported in
   the log and Clarification Log. Never silently skip an input.
6. **Never modify anything in `input_documents/`.** It is the user's read-only material.

## Structure
- `config/` — settings + REQ ID rules (JSON, no extra dependencies)
- `prompts/` — instruction text sent to Claude; edit wording here, not in code
- `input_documents/` — user-provided artifacts (read-only)
- `src/stlc_agent/` — pipeline code (readers → analysis → reports → review)
- `output/run_<timestamp>/` — all deliverables for one run
- `logs/` — pipeline run logs
- `tests/` — unit tests of the tool's own code (stdlib `unittest`)

## Run
```
python src/stlc_agent/main.py analyze
```
