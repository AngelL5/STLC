# STLC-AI-Agent — Step 1: Requirement Analysis (Analyse)

An AI-assisted pipeline that reads your project documents (BRD, SRS, user stories,
wireframes, architecture docs), extracts and IDs requirements, flags quality issues,
and produces four QA deliverables — with a mandatory human review gate.

**Scope:** STLC Step 1 only. No test scenarios/test cases are generated; other STLC
phases are intentionally not implemented.

## Deliverables (per run)
1. Requirement Clarification Log (`.md` + `.xlsx`)
2. Requirement Traceability Matrix (`.md` + `.xlsx`)
3. Testable Requirements list (`.md`)
4. Automation Feasibility Report (`.md`)

## Behavior guarantees
- **No invention** — requirements come only from your documents; every extraction must
  carry an exact source quote that is verified against the source text, otherwise the
  candidate is dropped and reported.
- **No invented answers** — the Clarification Log holds questions only; answers stay
  `[PENDING HUMAN ANSWER]` until a human fills them in.
- **No auto-approval** — `signoff.md` is generated blank. A human writes APPROVED or
  CHANGES REQUESTED. No code path can do it.
- **Traceability** — filename + page number (PDF) + section heading (.docx/.md) preserved
  on every requirement.
- **Honest failures** — unreadable/corrupt/empty files are reported in the Clarification
  Log, never silently skipped.

## Setup
1. Install Python 3.10+ (python.org).
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and paste your Anthropic API key.
4. Drop your documents into `input_documents/` (see its README).

## Run
```
python src/stlc_agent/main.py analyze
```

## Web application (Phase 1)
A localhost web application wraps this pipeline as the processing engine:
`start.bat` → http://localhost:8000 (see **README_WEBAPP.md**).

## Tests (tool's own code — not app test cases)
```
python -m unittest discover -s tests -v
```

## Layout
See `CLAUDE.md` for the map and the ground rules; see `output/README.md` for what a
run produces.
