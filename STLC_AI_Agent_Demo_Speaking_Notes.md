# STLC AI Agent — Demo Speaking Notes

Companion to `STLC_AI_Agent_Phase1_Deck.docx` — one page per slide.

**The one-line story to open with:**

> "This agent automates STLC Step 1 — Requirement Analysis. It reads the BRD, raises BA-quality clarification questions, a human answers them in Excel, and it produces the approved Baseline RTM with full traceability. The AI proposes — humans decide."

**Demo principle:** show, then say. Every live step below tells you what to click and the exact narration. The 1–3 minute Run 1 wait is not dead time — that is the pipeline narration moment.

---

## Before the demo — setup checklist

- [ ] **Check port 8000** is free — the SDLC platform backend also uses it: `netstat -ano | findstr :8000`
- [ ] **Start the server** fresh (no `--reload`, so edits need a restart): `python run_webapp.py --port 8000`
- [ ] **Open** http://localhost:8000 — you should land on the Login page
- [ ] **Backup project** — keep one already-completed project (e.g. `Default__CLaims_12`) untouched, so you can show approved outputs and the manifest even if a live run is slow
- [ ] **Pre-filled log** — keep a completed clarification log copy on the desktop for the Run 2 upload step

**Timing guide**

| Time | Activity |
|---|---|
| 0:00–0:05 | login + projects |
| 0:05–0:10 | documents + context file explanation |
| 0:10–0:15 | Run 1 submit + pipeline narration while it runs |
| 0:15–0:25 | clarification review + upload validation |
| 0:25–0:30 | Run 2 + approval + guarantees close |

---

## Slide 1 / 12 — Title & scope

**Say:**

> "The app is a FastAPI backend with a React frontend, running locally on port 8000. The flow is: Login → create Project → upload Documents → Run 1 → human Clarification Review → upload the answered log → Run 2 → Approval → Phase 1 complete. Only STLC Step 1 is automated — test design, execution and reporting are deliberately out of scope."

---

## Slide 2 / 12 — What the app does (the 30-second pitch)

**Say:**

> "Two runs, one human loop in between. **Run 1**: the agent reads the BRD, extracts atomic requirements — each one must carry a verified source quote — and raises clarification questions. **Then humans answer** those questions in Excel; the agent never answers its own questions. **Run 2**: it applies the answers, re-checks testability, and generates the final Baseline RTM. **Approval** is a human decision recorded with reviewer name and checksums."

**Emphasize — the hard rules are your differentiator:**

- **No invention** — every requirement traces to a verified quote
- **No invented answers** — answer fields stay `[PENDING HUMAN ANSWER]` until a human fills them
- **No auto-approval** — no code path can approve
- **Inputs frozen** — input documents are never modified

---

## Slide 3 / 12 — LIVE — Step 1: Login

**On screen**

- Open http://localhost:8000 — show the redirect to /login
- Sign in as **QA / Admin@123**
- Point at the sidebar footer: "Signed in as Tester (QA)" + Logout

**Say:**

> "Everything is gated. Unauthenticated visits redirect to the login page, and API calls return 401. Users live in a JSON config with PBKDF2-SHA256 hashed passwords, 200k iterations. The session is a signed cookie. There is also a toggle to disable the gate for offline demos, but the default setup here is login-required."

**If asked — why is there no password-change UI?**

> It is a team tool, not a public website — passwords are changed via CLI: `PYTHONPATH=src python -m stlc_agent.webapp.auth set-password QA <new-password>`

---

## Slide 4 / 12 — LIVE — Step 2: Projects

**On screen**

- Projects page → New Project → name it (e.g. Demo_Prebilling), client optional
- Show the created folder structure and the status badge
- Open the Requirement Analysis page — the working surface with stages

**Say:**

> "Each project is an isolated folder under projects/<client>/<project>. The full folder structure is created immediately — input, output for run 1 and run 2 drafts, approved output, intermediate data and logs. Duplicate names are refused, so documents from one project can never leak into another. The status badge moves from created → run 1 completed → review completed → completed as we go. The Requirement Analysis page is the working surface — stages light up as the project progresses."

---

## Slide 5 / 12 — LIVE — Step 3: Upload documents

**On screen**

- Drag in a small BRD (.docx) — show the "BRD/SRS present" banner
- Point at the separate Agent Context File section
- Remove button on a file (files removable until Run 1)

**Say:**

> "Uploads support DOCX, DOC, PDF, Excel, CSV, text, markdown and screenshots, up to 25 MB each. Important: uploading never starts the agent — submission is always an explicit click, so nothing runs by accident. Files can still be removed until Run 1 starts."

> "This second box is the **Agent Context File** — optional project-team guidance: background, tester focus areas, known gaps, glossary. The agent reads it *before* raising questions. So it will NOT ask what the context already answers, and it concentrates questions on the context's focus areas. It is never treated as a requirements source — it guides the questioning, it does not add requirements."

> "And if a file is corrupt or unreadable, it is reported honestly in the log — never silently skipped."

---

## Slide 6 / 12 — LIVE, CORE MOMENT — Step 4: Submit Run 1

**On screen**

- Click Run 1 — progress view with live stages appears
- This 1–3 minute wait is the pipeline narration window — use it

**Say (while it runs):**

> "Five stages. **One — read**: each document is parsed with format-aware readers — section headings for Word and markdown, pages for PDF, sheets for Excel. **Two — extract**: the AI proposes atomic requirements, but every candidate must carry a source quote that is verified against the document text. Unverifiable candidates are dropped and reported — never kept. That is the no-invention rule in code."

> "**Three — quality analysis**: a five-point checklist per requirement — measurable, acceptance criteria, completeness, consistency, scope — produces the BA-facing clarification questions. Deterministic checks add exact-duplicate, list-count and numbering findings. **Four**: feasibility and testability run in parallel — can each requirement be automated (Yes/No/Maybe) and is it testable as written (Fully/Partially/Blocked pending clarification). **Five**: deliverables are written to output/run_1/draft."

**If asked about performance:**

> "A 125-requirement BRD took about 2.5 minutes; feasibility and testability run concurrently, and stage timings are logged per run under logs/."

---

## Slide 7 / 12 — LIVE — Run 1 deliverables

**On screen**

- Completed run → show the in-app clarifications table
- Open output/run_1/draft — the xlsx pair + requirements.json + review files

**Say:**

> "Three things come out. The **Requirement Clarification Log** — 19 columns: question IDs in the format CQ-run-number, linked REQ IDs, source document and section, the question, issue type, impact if not clarified, automation feasibility — and the answer columns. All answer columns start as PENDING HUMAN ANSWER — questions only, the agent never fills them."

> "The **Baseline RTM** — 11 columns linking REQ ID to requirement, level, source, category, clarification IDs, clarification outcome, feasibility verdict, testability and review status — with a `_Legend` sheet explaining every column and value. And **requirements.json** — every requirement with its verified source quote — that is the audit backbone. The review folder carries a checklist and a blank signoff."

---

## Slide 8 / 12 — LIVE — Step 5: Clarification Review

**On screen**

- Expand 2–3 rows in the in-app table
- Fill an answer form live (Expected Response, Answered By, On, Status) and click Save answers
- Also show the Excel alternative: download + upload

**Say:**

> "Questions are visible in-app with expandable detail showing the source quote and linked requirements. I can answer two ways — directly here in the form: Expected Response, Answered By, Answered On, Status from the dropdown; partial saves are fine, and once every question is answered the completed log registers itself and Run 2 unlocks. Or the Excel round-trip: download, fill the same human columns, upload — same validation either way, latest answered log wins. The agent never writes these fields."

**Highlight — the resolution rule:**

> "A question counts as *Resolved* in the RTM only when the answer is filled **and** Status is set to a closed value — Answered, Closed, Resolved, and so on. If I leave Status at Open with an answer in place, the RTM honestly says 'Answered — closure pending'. That wording is deliberate: an answer alone is not a resolution; Status is the human's closure decision."

---

## Slide 9 / 12 — LIVE — Step 6: Upload the completed log

**On screen**

- Optional show of strictness: upload the blank log first so validation errors appear
- Then upload the pre-filled log — it passes

**Say:**

> "Validation is strict, with precise row-level errors instead of guessing. Four checks: **structure** — the header row must match the generated template exactly; **provenance** — the metadata sheet must match this project and Run 1, so a log from another project is refused; **rows** — every question needs a completed row: a real answer — blank or PENDING is refused — plus Answered By, On, and Status; **order** — rows are matched by serial number and REQ ID, so re-sorted rows are detected."

> "Optionally I can upload a **revised BRD** — I choose which document it replaces, the original is preserved, up to 3 revisions tracked as v1 to v4, and Run 2 always uses the latest."

---

## Slide 10 / 12 — LIVE — Step 7: Run 2

**On screen**

- Submit Run 2 — it is faster than Run 1

**Say:**

> "Run 2 applies the human answers. Clarification outcomes update to Resolved, Answered — closure pending, or Open — and every requirement keeps its traceability. Testability is re-checked only where questions are still open — answered requirements are not re-billed to the AI. If a revised document was supplied, it is diffed against the original — sections added, removed, changed — only the new content is re-extracted, and genuinely new requirements get their own quality check. The final RTM and clarification log land in output/run_2/draft, ready for approval."

---

## Slide 11 / 12 — LIVE — Step 8: Approval — Phase 1 complete

**On screen**

- Final review page → enter reviewer name → Approve
- Open output/approved/ and show approval_manifest.json

**Say:**

> "The last human gate — the pipeline never approves on its own. Approval requires a reviewer name for attribution, plus optional comments. On approve, the BRD and the approved Baseline RTM are copied into output/approved together with an approval manifest — SHA-256 checksums, the decision, the reviewer, the timestamp — and the decision is recorded in the signoff file. Approved outputs are frozen evidence: checksummed, attributed, timestamped — ready for audit or handover."

> "Request Changes opens a guided popup instead: re-upload a corrected Baseline RTM — approving then freezes YOUR corrected file as the approved baseline — or update a clarification answer by its Run 2 Question ID, CQ-2-something, right inside the popup, then hit Start Run 2 Revalidation. It keeps the project open for another round. On approval, the completion flags switch on — those are the execution gate that future STLC phases would consume."

> "Email notifications keep the whole team in the loop: when Run 1 creates the clarification log, the app mails the project's BAs — with the other team members on CC — asking them to update the gap analysis; when Run 2 completes, it mails that approval is PENDING for that project; and on approval it mails the confirmation with the reviewer, decision and checksums — all signed 'Regards, STLC AI Agent'. Recipients are configured in the settings file, SMTP credentials in config/mail.json. Sending is best-effort: a mail failure never blocks or undoes anything — the UI says exactly what happened."

---

## Slide 12 / 12 — Guarantees & quality bar (the close)

**Say:**

> "To summarize what makes this trustworthy as a QA tool: no invention — requirements come only from uploaded documents with verified quotes; questions only — the agent never writes answers; no auto-approval; full traceability — every requirement keeps its document and section, and the RTM links requirement to clarification to feasibility to testability. Questions are neutral, BA-facing, anchored in the document's own vocabulary — no chat-style phrasing. With a context file, questions are focused instead of a blind checklist. And the whole thing is backed by 364 offline unit tests that run without spending a single AI token."

**Closing line:**

> "The principle of the whole system: the AI does the reading, comparing and drafting — every answer and every approval stays with a human."

---

## Q&A — Likely demo questions & answers

| Question | Answer |
|---|---|
| What if the AI hallucinates a requirement? | It cannot survive — every candidate needs a source quote verified against the document text; unverifiable ones are dropped and reported. |
| Can two people answer different questions? | Yes — Answered By/On is per row in Excel; the log is the collaboration surface. |
| What if the BA uploads the wrong file? | Provenance check — the metadata sheet must match this project and Run 1; wrong files are refused with row-level errors. |
| How do you know outputs weren't edited after approval? | SHA-256 checksums in approval_manifest.json — any post-approval edit breaks the match. |
| How long is a run? | 1–3 minutes typical; stage timings are logged per run under logs/. |
| What model powers it? | The analysis path is model-configurable via settings (currently glm-4.5-air through a relay); the pipeline itself is model-agnostic. |
| Cost per run? | Roughly 8–10 relayed AI calls per Run 1; the 364 unit tests run fully offline. |
| How do the email notifications work? | Recipients go in config/settings.json, SMTP credentials in config/mail.json (Outlook-ready). Run 1 completion mails the project's BAs (team CC'd) to update the gap analysis; Run 2 completion mails approval-pending and approval mails the confirmation — all best-effort; a mail failure never blocks anything. |
