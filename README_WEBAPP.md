# STLC AI Agent — Localhost Web Application (Phase 1: Requirement Analysis)

A professional localhost web application that wraps the **existing Python
Requirements Agent** as its processing engine. Phase 1 only: create a client
project → upload BRD/SRS + supporting documents → Run 1 → download & complete
the Requirement Clarification Log → Run 2 → review & approve the final
Baseline RTM. No cloud, no Docker, no paid hosting, no API keys in the
frontend.

---

## 0. Login + pending notifications

The app is gated by a **mail ID + password** sign-in page (`/login`).
Credentials live in `config/webapp_users.json` as PBKDF2 hashes — see
**LOGIN_SETUP.md** for registered mails, adding users and turning the gate off
(`webapp.require_login: false` in `config/settings.json`).

When the signed-in mail has work waiting, the app shows it: an amber
**"Pending for you (N)"** banner on the Dashboard and Projects pages plus a
bell chip in the sidebar. Items are computed from live project state —
clarification answers waiting → shown to the project's **BA** members;
Baseline RTM approval waiting → shown to the project's **Project Manager**
members (team mails are entered on the Create Project form; projects without
team mails belong to everyone). See `GET /api/session/pending`.

---

## 1. Application architecture

```
┌────────────────────────────┐        ┌──────────────────────────────────┐
│  React + Vite frontend     │  HTTP  │  FastAPI backend (localhost:8000)│
│  frontend/  (built to      │ ─────► │  src/stlc_agent/webapp/          │
│  frontend/dist, served by  │  /api  │   routers.py   REST endpoints    │
│  the backend in production)│        │   storage.py   project workspaces│
└────────────────────────────┘        │   engine.py    Run 1 / Run 2     │
                                      │   clarification_io.py  log gate  │
                                      │   approval.py  human approval    │
                                      └───────────┬──────────────────────┘
                                                  │ reuses UNCHANGED
                                      ┌───────────▼──────────────────────┐
                                      │  Existing pipeline components    │
                                      │  readers → extractor (anti-      │
                                      │  invention) → quality →          │
                                      │  feasibility → testability →     │
                                      │  traceability → Excel reports →  │
                                      │  approval gate                   │
                                      └──────────────────────────────────┘
```

**Storage decision — filesystem, not SQLite.** The task allowed SQLite, but
the approved architecture document (`docs/STLC_Phase1_Architecture_v1.0.docx`,
§10) explicitly mandates: *"Filesystem is the single source of truth; no
database."* The web application follows the architecture: each project is an
isolated folder tree plus a machine-readable `project.json` (documents, run
records, completion flags, approval record). No DB dependency, no migrations,
everything inspectable in Explorer.

**Per-project workspace (task §13):**

```
Projects/<Client_Name>/<Project_Name>/
  input/brd | input/srs | input/supporting_documents | input/review_documents
  output/run_1/draft/    output/run_2/draft/    output/approved/
  templates/  intermediate/  config/  logs/
  project.json
```

**Reuse, not duplication.** The engine (`webapp/engine.py`) calls the same
`RequirementExtractor` (with source-quote verification), `QualityChecker`,
`FeasibilityAssessor`, `TestabilityAssessor`, `build_rtm_rows`, Excel
template writers and `finalize_approved_outputs` used by the CLI pipeline.
The AI client is injected via a factory, so tests run fully offline.

**Token saving in Run 2 (task §9):** unchanged documents are never
re-processed (Run 1 records are reused from `intermediate/run_1_data.json`);
only a revised BRD/SRS is diffed and re-extracted; feasibility is reused;
testability is re-assessed only where clarifications are still open.

---

## 2. Exact files created and modified

### Created
| File | Purpose |
|---|---|
| `run_webapp.py` | Backend entry (`python run_webapp.py`) |
| `start.bat` / `start-dev.bat` / `run_tests.bat` | One-click start / dev mode / tests |
| `src/stlc_agent/webapp/__init__.py` | Webapp package |
| `src/stlc_agent/webapp/settings.py` | Webapp config (projects root, size limit, types) |
| `src/stlc_agent/webapp/storage.py` | Project workspaces, documents, run records, flags |
| `src/stlc_agent/webapp/serialization.py` | run_data.json persistence (Run 1 → Run 2 reuse) |
| `src/stlc_agent/webapp/clarification_io.py` | Completed-log parsing + validation |
| `src/stlc_agent/webapp/engine.py` | Run 1 / Run 2 execution (reuses pipeline) |
| `src/stlc_agent/webapp/approval.py` | Approval recording + finalization |
| `src/stlc_agent/webapp/routers.py` | REST API |
| `src/stlc_agent/webapp/app.py` | FastAPI app + static/SPA serving |
| `src/stlc_agent/readers/xlsx_reader.py` | Excel input reader (meeting-approved format) |
| `frontend/` (package.json, vite.config.js, index.html, src/**) | React UI: Dashboard, Projects, Requirement Analysis workspace, Run History, Output Documents, Settings |
| `tests/webapp/` (helpers + 6 test modules) | Offline webapp test suite |

### Modified (integration changes — necessary for the app, all tested)
| File | Change | Why |
|---|---|---|
| `templates/clarification_log_template.json` | 19-column manager layout (Sl No, Question ID, … Run) | Task §8 mandates the column set |
| `src/stlc_agent/reports/clarification_log.py` | New column mapping + `_Metadata` sheet; `save()` gains backward-compatible kwargs | Same template everywhere; metadata proves project/run on upload |
| `templates/baseline_rtm_template.json` + `reports/rtm_report.py` | Added "Clarification Outcome" column | Task §11 (relevant clarification outcome in final RTM) |
| `src/stlc_agent/models/schemas.py` | `missing_acceptance_criteria` / `not_testable` issue types, human review fields on `ClarificationItem`, `clarification_outcome` on `RTMRow` (all defaulted = backward compatible) | Task §8 issue vocabulary; Run 2 answer handling |
| `src/stlc_agent/analysis/traceability.py` | Outcome computation + resolved-status rule | A blank answer is never a resolution |
| `src/stlc_agent/prompts/quality_analysis.md` | Documents the two new issue types | Prompt wording lives in prompts/ per CLAUDE.md |
| `src/stlc_agent/config.py` | `.xlsx` added to `READABLE_EXTENSIONS` | Excel is a meeting-approved input format |
| `src/stlc_agent/main.py` | `XlsxReader` registered in the reader registry | Same |
| `config/settings.json` | Added `webapp` section (projects root, file-size limit, allowed types) | Configurable limits, nothing hardcoded |
| `requirements.txt`, `.gitignore` | FastAPI/uvicorn/python-multipart/httpx; `Projects/`, frontend dirs | Dependencies & hygiene |
| `tests/test_excel_templates.py` | Template test updated to the manager-approved headers | Template columns changed by task §8 |

The CLI pipeline (`python src/stlc_agent/main.py analyze`) keeps working
unchanged — all 122 pre-existing tests still pass.

---

## 3. Screens and modules

- **Dashboard** — Total / In Progress / Phase 1 Completed / Pending
  Clarifications cards; Run 1 & Run 2 completion counts; Recent Projects with
  Phase-1 status, Run 1/Run 2 state and approval; Recent Runs. All values come
  from real stored workspaces (no fake data anywhere).
- **Projects** — list + create (Client Name, Project Name, Description,
  Created date). Duplicate creation is refused; workspaces are isolated.
- **Requirement Analysis / Project Workspace** — Phase-1 workflow tracker
  (7 stages); document upload (drag & drop, BRD/SRS/Supporting, size & type
  validation, remove before submission); explicit **Submit for Run 1**
  (uploading never starts the agent); live run status (Queued → Processing
  stage → Completed / Failed) with real stage names; success banner
  *"Requirement Clarification Log generated successfully."* with download
  links; Clarification Review (download log → upload completed log with
  validation → optional revised BRD/SRS upload → **Run 2**); Final Review &
  Approval (Approve / Request Changes with reviewer name, approved files +
  manifest).
- **Run History** — every run across projects (number, attempt, documents
  used, status, outputs, clarification counts, approval), expandable file
  lists with downloads; failed attempts archived, history never overwritten.
- **Output Documents** — per project: Approved documents, Requirement
  Clarification Log, Baseline RTM, draft/supporting artifacts — all links
  stream the real backend files.
- Planned STLC phases (2–6) appear in the sidebar as **Planned** and are not
  implemented.

---

## 4. Localhost startup commands

```bat
:: Option A - one click (recommended for the demo):
start.bat                       :: http://localhost:8000 (opens the browser)

:: Option B - manually:
pip install -r requirements.txt
python run_webapp.py            :: http://localhost:8000

:: Development mode (hot reload):
start-dev.bat                   :: backend :8000 + vite :5173

:: Offline tests (no AI calls, no tokens):
run_tests.bat                   :: or: python -m unittest discover -s tests -v
```

Requirements: Python 3.10+ (`.env` with `ANTHROPIC_API_KEY` for real runs),
Node.js 18+ only if you want to rebuild the frontend (`cd frontend &&
npm install && npm run build` — already built and committed in `frontend/dist`).

**Analysis engine** (`config/settings.json` → `webapp.analysis_mode`):
- `"ai"` (default) — LLM analysis through the configured relay
  (`model: glm-4.5-air` + `.env` credentials). Produces content-aware
  clarification questions anchored in the document's own vocabulary
  (~2–3 per requirement: scope, measurable acceptance criteria, exception
  paths). Costs tokens per run (extraction + quality + feasibility calls).
- `"local"` — deterministic offline rule engine: instant, no API key, but
  template-style questions only.

---

## 5. How to create a project
1. Open http://localhost:8000 → **Projects** → **New Project**.
2. Fill Client Name (required), Project Name (required), Description.
3. **Project Team** (optional): add people per category — **Project
   Manager**, **BA**, **Team Member** — with name and mail ID. Each
   category has an **Add** (+) button for more entries and an × to remove
   an entry. Names and categories are shown in the project workspace;
   mail IDs are stored (for notifications) but not displayed.
4. **Create Project** → an isolated workspace is generated under
   `Projects/<client>/<project>/` (existing projects are never overwritten).
5. The workspace shows a **Project Team** card — names grouped by category,
   with per-category + Add (name + optional mail ID) and × delete options.
   The card is **collapsed by default** (shows the member count; click to
   expand/manage) so the names don't clutter the working steps. Team mail
   IDs drive the Run 1 clarification-mail addressing (To: BAs, CC: others,
   see §9a). API: `POST /api/projects/{id}/team`,
   `DELETE /api/projects/{id}/team/{member_id}`; team is stored in
   `project.json` (`team_members`).

## 6. How to perform Run 1
1. Open the project workspace (Projects → click, or **Requirement Analysis**).
2. Choose the upload type (BRD / SRS / Supporting) and drag & drop the files.
   At least one **BRD or SRS** is mandatory — validation messages are shown
   otherwise. Files can be removed before submission.
3. Optional: upload an **Agent Context File** (project-team guidance —
   background, tester focus areas, known gaps, glossary). The agent reads it
   before raising clarification questions: it will NOT ask what the context
   already answers, and it concentrates questions on the context's focus
   areas. The context file is never extracted as requirements.
4. Click **Submit for Run 1 — Requirement Analysis** and confirm. The run
   appears as Queued → Processing (with live stage: reading, extracting,
   quality, feasibility & testability, writing deliverables) → Completed.
5. When it finishes you get *"Requirement Clarification Log generated
   successfully."* plus download links for
   `Requirement Clarification Log.xlsx` and the draft `Baseline RTM.xlsx`.
   (See `CONTEXT_FILE_SUPPORT.md` for the verified live results.)

## 7. How to answer the Clarification Log — in the app or in Excel

There are two equivalent ways to fill the human answer fields; both are
human-only (the agent never writes them):

**Option A — in the app (new):** in **Clarification Review**, click any question
row to expand it and fill the answer form directly: **Expected Response
(BA/Client)**, **Answered By**, **Answered On**, **Status** (dropdown:
`Open/Answered/Closed/Resolved/Completed/Clarified/Approved`) plus the optional
**Resolution Status / Remaining Gap / Follow-up Question**. Click **Save
answers** — partial saves are allowed ("Saved 3 of 7 answered"). Once EVERY
question carries a real answer, the completed log is registered automatically
and Run 2 unlocks — exactly like a successful Excel upload (latest answered
log wins).

**Option B — Excel round-trip:** the **Clarification Review** card carries a
**Download Clarification Log** bar at the TOP (no scrolling to the bottom);
click it to get `Requirement Clarification Log.xlsx`
(19 columns: Sl No, Question ID `CQ-<run>-<n>`, Req ID, Source Document &
Section, Requirement (short), Queries, Type of Issue, Impact if NOT
clarified, Automation Feasibility, Asked By, Asked On, Expected Response
(BA/Client), Answered By, Answered On, Status, Resolution Status,
Remaining Gap, Follow-up Question, Run) and fill **only** the human columns:
**Expected Response (BA/Client)**, **Answered By**, **Answered On**,
**Status** (e.g. `Answered`) — and optionally the follow-up tracking columns.
Agent columns (Sl No … Run) and the `_Metadata` sheet must stay untouched.
A blank answer is never accepted as a resolution.
Logs generated with an older column layout cannot be re-uploaded (the
header row is validated exactly) — regenerate the log via the app instead.

**Resolution rule (both paths):** a question only counts as *Resolved* in the
RTM when the answer is filled **and** Status is set to a closed value
(`Answered`, `Closed`, `Resolved`, `Completed`, `Clarified`, `Approved`).
Answers with Status left at `Open` show as *"Answered — closure pending"* in
the RTM's Clarification Outcome column.

## 8. How to upload the completed log and perform Run 2
1. Upload the completed file in **Clarification Review** — the backend
   validates template structure, project & Run 1 match, and answer
   completeness, and reports precise row-level errors otherwise.
2. Optional: upload a **revised BRD/SRS** (choose what it replaces; the
   original is preserved) and tick *"Include the revised document in Run 2"*.
   Meeting rule: up to **3 revised submissions per project** (the initial
   upload is not counted) — versions are tracked as initial = v1, revisions
   = v2/v3/v4, each recording which previous document it supersedes, and
   Run 2 always uses the latest revision.
3. Click **Start Run 2 — Revalidation**. Run 2 applies the answers,
   re-checks testability (only where items are still open), diffs and
   re-extracts the revised document only, and generates the **final
   Baseline RTM.xlsx** + final Clarification Log in `output/run_2/draft/`.

## 9. How to approve and download final outputs
1. In **Final Review & Approval**, download and review the final RTM. The RTM
   workbook carries a **`_Legend` sheet** explaining every column, its value
   vocabulary (numbering validation, levels, feasibility, testability) and the
   clarification-resolution rule.
2. Enter the **reviewer name** (required — approval is attributed to a
   person), optionally add comments.
3. Click **Approve Final Outputs** (or **Request Changes**). Approval:
   - saves the approved BRD/SRS + `Baseline RTM_approved.xlsx` into
     `output/approved/` with `approval_manifest.json` (sha256 checksums,
     decision, reviewer, timestamp),
   - records the decision in the run's `review/signoff.md` audit trail,
   - sets the completion flags (`final_output_generated`,
     `agent1_execution_completed`) — Phase 1 shows **Completed**, and future
     agents can use these flags as their execution gate,
   - optionally sends an **email notification** (see §9a).

### 9b. Request Changes — guided update flow

Clicking **Request Changes** records the decision (reviewer name required)
and immediately opens a guided popup: **where do you want to update?**

1. **Baseline RTM** — download the final `Baseline RTM.xlsx` (link at the
   top of the popup), make your corrections in Excel, and re-upload the
   corrected `.xlsx` right there. The correction is stored as
   `Baseline RTM_reviewer_corrected.xlsx` (a newer correction replaces an
   older one; the run's own outputs are never touched). **Approving
   afterwards freezes YOUR corrected file** — not the run's output — as the
   approved baseline, and `approval_manifest.json` records
   `baseline_rtm_source: reviewer-corrected upload (Request Changes flow)`
   plus the corrected file's sha256 for the audit trail.
2. **Clarification Log** — updates apply to the **Run 2 final** log the
   approver sees at Final Review (a download link for it sits at the top of
   this branch). The popup asks whether you know the **Question ID**:
   - **Yes:** type the Run 2 ID (e.g. `CQ-2-3`; a plain number or the old
     `CQ-1-3` spelling works too — carry-over questions keep their number)
     and press Find — the question opens inline with the full answer form
     (Expected Response, Answered By/On, Status, …). Use **+ Add** to open
     more questions, then **Save answers** (same validation as the
     Clarification Review stage). Saving re-renders the **Run 2 final
     Clarification Log** with the new answers and, for carry-over questions,
     keeps the Run 1 side consistent so Run 2 can re-run right away.
   - **No:** upload the completed `Requirement Clarification Log.xlsx`
     again — the **Run 2 final log or the Run 1 log** both work; the file's
     `_Metadata` sheet says which run it belongs to and it is validated
     against that run's questions. The latest completed log wins.
   - After either path, **Start Run 2 Revalidation** (button in the same
     popup) regenerates the Baseline RTM with the updated answers, and the
     reviewer approves again.

Corrupt/non-`.xlsx` uploads are rejected honestly; a failed re-upload never
removes the earlier correction. API: `POST /api/projects/{id}/baseline-rtm`.

### 9a. Email notifications (Outlook / any SMTP)

Three notifications, all sent as **plain text + HTML**
(multipart/alternative). Outlook renders plain text in a proportional font
where space padding can never align, so the HTML part carries "Project
details" as a table with truly aligned value columns — the plain-text part
remains the fallback. All are signed `Regards, STLC AI Agent` and show the
short project name (no project ID):

1. **Run 1 completed — clarification log created**: sent automatically when
   Run 1 finishes, so the gap analysis gets updated without delay. Subject:
   `Clarification Log Created: Please Update the Gap Analysis, <Project
   Name>`. **To: the project's BA members; CC: the other team members**
   (team mail IDs come from the Project Team card); when the project has no
   team mails, the globally configured recipients are used. The mail carries
   the project name, the clarification-log creation time, the number of
   clarification questions, and asks the BA to update the gap analysis (in
   the app or in the downloaded Excel log).
2. **Run 2 completed — approval pending**: sent automatically when Run 2
   finishes. Subject: `Run 2 (Revalidation) Completed: Baseline RTM Pending
   Approval, <Project Name>`. The greeting uses the reviewer's name derived
   from the configured mail ID (e.g. `rajeshwari@…` → "Hi Rajeshwari,"), and
   the mail states `Approval Status: PENDING` for that project, asking the
   reviewer to record the decision in the web app.
3. **Approval confirmation**: sent on APPROVED. Subject:
   `Approval Completed: Baseline RTM Approved, <Project Name>`. Greets the
   reviewer by name and carries the decision, reviewer, comments, timestamp
   and the approved files (with role labels) and their sha256 checksums
   from the approval manifest.

Configure recipients in `config/settings.json`:

```json
"webapp": {
  "email_notifications": { "enabled": true, "recipients": ["lead@example.com"] }
}
```

SMTP credentials live in **`config/mail.json`** (one editable config file):
`smtp_host` (default Outlook: `smtp.office365.com`), `smtp_port` (587),
`smtp_user`, `smtp_password`, `smtp_sender`, `smtp_use_tls` (true — STARTTLS).
Values there take priority; `.env` `SMTP_*` keys still work as a fallback.
Note: this file contains the password — **exclude `config/mail.json` when
zipping/sharing the project**.

Sending is best-effort in all cases: **a run completion or an approval is
never blocked, failed or undone by a mail failure** — the approval UI shows
"notification sent to N recipient(s)" or the honest error, and run mail
failures are logged. With the feature disabled (default), no email is sent
and no email fields appear at all. Note: many Outlook/O365 tenants require
an app password or block SMTP AUTH entirely; the failure message will say so.

## 10. Offline test results

```
python -m unittest discover -s tests -p "test_*.py"
Ran 364 tests in ~75s — OK
```

- 122 pre-existing pipeline tests (unchanged behavior) ✓
- 76 new webapp tests, all offline (the AI client is replaced by a `FakeClient`;
  **no API calls, no tokens spent**): project creation & isolation, slug
  safety, upload validation (type/size/empty/duplicate), mandatory BRD/SRS
  gate, Run 1 flow with a fake AI client (status transitions, deliverables,
  19-column log, numbering MATCH/MISMATCH, completion flags), failed-run
  archiving & re-run, Clarification Log generation, completed-log validation
  (blank answers, placeholders, wrong project/run, modified template,
  re-sorted rows all rejected), Run 2 workflow, token-saving assertions
  (zero extraction calls without a revised document), revised-BRD diff &
  re-extraction with continued REQ numbering, run-history preservation, RTM
  generation, approval workflow & manifest, download endpoints incl.
  traversal rejection, dashboard metrics.

## 11. Remaining open business decisions

1. **Approved BRD/SRS semantics** (architecture §8, preserved by design):
   approval currently saves the *original reviewed copy* + approved RTM; the
   alternative (a human-revised approved baseline) awaits manager
   confirmation. Queryable via `GET /api/settings → decisions`.
2. **Source-number pattern list** (`config/id_rules.json` notes): confirm the
   BR/SRS/FR/NFR/UC/US pattern set with the manager.
3. **Run retention policy**: Phase 1 keeps run_1 + run_2 per project with
   failed attempts archived as `attempt_<timestamp>` — a formal
   retention/archival policy is open (architecture §16).
4. **Web-approval recording**: approving through the UI writes the reviewer's
   explicit decision into `review/signoff.md` (the same human act as editing
   the file, with name + origin recorded). If your policy requires hand-editing
   signoff.md even with the app, that's a one-line change in
   `webapp/approval.py`.
