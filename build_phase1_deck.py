"""Builds STLC_AI_Agent_Phase1_Deck.docx — a slide-per-page walkthrough of the
web application from the login page to Phase 1 completion.

Run:  python build_phase1_deck.py
Out:  STLC_AI_Agent_Phase1_Deck.docx (project root)
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

INDIGO = RGBColor(0x4F, 0x46, 0xE5)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
GREEN = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xB4, 0x53, 0x09)


def add_slide(doc, number, title, subtitle=None):
    """Start a new page styled like a slide header. Returns nothing."""
    page = doc.add_paragraph()
    page.add_run().add_break(WD_BREAK.PAGE)
    if number:
        tag = page.add_run(f"Step {number} / 8   ")
        tag.font.size = Pt(11)
        tag.font.bold = True
        tag.font.color.rgb = INDIGO
        tag.font.name = "Calibri"
    head = page.add_run(title)
    head.font.size = Pt(26)
    head.font.bold = True
    head.font.color.rgb = SLATE
    head.font.name = "Calibri"
    if subtitle:
        sub = doc.add_paragraph()
        run = sub.add_run(subtitle)
        run.font.size = Pt(13)
        run.font.italic = True
        run.font.color.rgb = MUTED
        run.font.name = "Calibri"
    doc.add_paragraph()


def bullets(doc, items, size=12, indent=0):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        if indent:
            p.paragraph_format.left_indent = Inches(0.5 + 0.3 * indent)
        if isinstance(item, tuple):
            lead, rest = item
            run = p.add_run(lead)
            run.font.bold = True
            run.font.size = Pt(size)
            run.font.color.rgb = SLATE
            run.font.name = "Calibri"
            run2 = p.add_run(rest)
            run2.font.size = Pt(size)
            run2.font.color.rgb = SLATE
            run2.font.name = "Calibri"
        else:
            run = p.add_run(item)
            run.font.size = Pt(size)
            run.font.color.rgb = SLATE
            run.font.name = "Calibri"


def note(doc, text, color=AMBER):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.italic = True
    run.font.color.rgb = color
    run.font.name = "Calibri"
    p.paragraph_format.space_before = Pt(8)


def build():
    doc = Document()
    section = doc.sections[0]
    section.orientation = 1  # landscape
    section.page_width, section.page_height = Inches(11.69), Inches(8.27)
    section.left_margin = section.right_margin = Inches(0.8)
    section.top_margin = section.bottom_margin = Inches(0.6)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(12)

    # ---------- title slide ----------
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("STLC AI Agent")
    r.font.size = Pt(40)
    r.font.bold = True
    r.font.color.rgb = INDIGO
    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t2.add_run("Requirement Analysis — Phase 1")
    r.font.size = Pt(24)
    r.font.color.rgb = SLATE
    t3 = doc.add_paragraph()
    t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t3.add_run("Step-by-step walkthrough: from the login page to Phase 1 completion")
    r.font.size = Pt(14)
    r.font.italic = True
    r.font.color.rgb = MUTED
    doc.add_paragraph()
    bullets(
        doc,
        [
            ("Application:  ", "FastAPI backend + React frontend, served locally at http://localhost:8000"),
            ("Purpose:  ", "automate STLC Step 1 — analyse requirement documents, raise BA-facing "
                           "clarification questions, revalidate with human answers, and produce the approved Baseline RTM"),
            ("Flow:  ", "Login → Project → Documents (+ optional context file) → Run 1 → Clarification Review "
                        "→ completed log upload (+ optional revised BRD) → Run 2 → Approval → Phase 1 complete"),
        ],
        size=13,
    )

    # ---------- what happens inside ----------
    add_slide(doc, "", "What this app does (Phase 1 scope)", "Only STLC Step 1 — requirement analysis — is automated; later STLC phases are out of scope.")
    bullets(
        doc,
        [
            ("Upload  ", "the BRD/SRS (DOCX, DOC, PDF, XLSX, XLS, CSV, TXT, MD + screenshots; max 25 MB each) plus any supporting documents."),
            ("Run 1  ", "reads the documents, extracts requirements with verified source quotes, and raises targeted clarification questions."),
            ("Human answers  ", "are filled in the app or in Excel — the agent never answers its own questions; every answer field starts as [PENDING HUMAN ANSWER]."),
            ("Run 2  ", "applies the answers, re-checks testability, re-extracts a revised document if supplied, and generates the final Baseline RTM."),
            ("Approval  ", "is a human decision recorded with reviewer name, checksums and an audit trail — no code path can approve automatically."),
        ],
    )
    note(doc, "Hard rules enforced everywhere: no invention, no invented answers, no auto-approval, full traceability "
              "(document + section for every requirement), honest reporting of unreadable inputs, input documents are never modified.")

    # ---------- step 1 login ----------
    add_slide(doc, 1, "Login", "Everything behind the app is gated until you sign in.")
    bullets(
        doc,
        [
            ("Open  ", "http://localhost:8000 — unauthenticated visits are redirected to /login (API calls return 401)."),
            ("Sign in  ", "with User ID  QA   /   Password  Admin@123."),
            ("Session  ", "is a signed cookie; the sidebar footer then shows “Signed in as Tester (QA)” with a Logout link."),
            ("Accounts  ", "live in config/webapp_users.json with PBKDF2-SHA256 hashed passwords (200k iterations); "
                           "passwords can be changed via  PYTHONPATH=src python -m stlc_agent.webapp.auth set-password QA <new-password>."),
            ("Toggle  ", "webapp.require_login in config/settings.json can disable the gate for offline demos; the default in code is off so tests/CLI stay open."),
        ],
    )

    # ---------- step 2 projects ----------
    add_slide(doc, 2, "Projects — create or open a workspace", "Each project is an isolated folder under projects/<client>/<project>.")
    bullets(
        doc,
        [
            ("Projects page  ", "lists every project with its status (created → run1_completed → review_completed → completed)."),
            ("New project  ", "needs a project name (client name optional — defaults to “Default”); the folder structure "
                              "(input/, output/run_1/draft, output/run_2/draft, output/approved, intermediate/, logs/) is created immediately."),
            ("Isolation  ", "duplicate names are refused; documents, runs and outputs of one project never leak into another."),
            ("Requirement Analysis page  ", "is the working surface for the active project — stages light up as the project progresses."),
        ],
    )

    # ---------- step 3 documents ----------
    add_slide(doc, 3, "Upload documents", "Uploads never start the agent — submission is always an explicit click.")
    bullets(
        doc,
        [
            ("Source documents  ", "drag & drop the BRD/SRS (and supporting files). A banner confirms when a BRD/SRS is present; "
                                   "files can be removed until Run 1 starts."),
            ("Agent Context File (optional)  ", "project-team guidance for this BRD — background, tester focus areas, known gaps, glossary. "
                                                "The agent reads it before raising questions: it will NOT ask what the context already answers, "
                                                "and it concentrates questions on the context's focus areas. It is never extracted as a requirements source."),
            ("Everything is recorded  ", "unreadable/corrupt/empty files are reported honestly — never skipped silently."),
        ],
    )

    # ---------- step 4 run 1 ----------
    add_slide(doc, 4, "Submit Run 1 — what happens inside", "One click starts the pipeline; live stages are shown while it runs (typically 1–3 minutes).")
    bullets(
        doc,
        [
            ("1. Read  ", "each document is parsed with format-aware readers (section headings for DOCX/MD, pages for PDF, sheets for XLSX)."),
            ("2. Extract  ", "the AI proposes atomic requirements; every candidate must carry a source quote that is verified against the document "
                             "text — unverifiable candidates are dropped and reported, never kept."),
            ("3. Quality analysis  ", "a five-point checklist per requirement (measurable, acceptance criteria, completeness, consistency, scope) "
                                      "produces BA-facing clarification questions; deterministic checks add exact-duplicate, list-count and numbering findings."),
            ("4. Feasibility & testability  ", "run in parallel — can each requirement be automated (Y/N/Maybe), and is it testable as written "
                                               "(Fully / Partially / Blocked pending clarification)."),
            ("5. Deliverables  ", "are written to output/run_1/draft/: Requirement Clarification Log.xlsx, Baseline RTM.xlsx (+ _Legend sheet), "
                                 "requirements.json, review checklist and a blank signoff."),
        ],
    )

    # ---------- run 1 deliverables ----------
    add_slide(doc, "", "Run 1 deliverables", "Generated in output/run_1/draft/")
    bullets(
        doc,
        [
            ("Requirement Clarification Log.xlsx  ", "19 columns (Sl No, Question ID CQ-<run>-<n>, Req ID, Source Document & Section, "
                                                     "Requirement (short), Queries, Type of Issue, Impact if NOT clarified, Automation Feasibility, "
                                                     "Asked By/On, Expected Response (BA/Client), Answered By/On, Status, Resolution Status, "
                                                     "Remaining Gap, Follow-up Question, Run). Questions only — all answer columns are human-only."),
            ("Baseline RTM.xlsx  ", "11 columns: REQ ID, Requirement, Level, Source Document, Section, Category, Clarification IDs, "
                                   "Clarification Outcome, Feasibility Verdict, Testability, Review Status. The _Legend sheet explains every "
                                   "column and value vocabulary."),
            ("requirements.json  ", "every extracted requirement with its verified source quote, section, level and category — the audit backbone."),
            ("review/  ", "review_checklist.md and signoff.md with blank decision fields (approval is a human edit only)."),
        ],
    )

    # ---------- step 5 clarification review ----------
    add_slide(doc, 5, "Clarification Review — read, answer, verify", "Answer directly in the app or via the Excel round-trip — both paths are human-only and equivalent.")
    bullets(
        doc,
        [
            ("In-app table  ", "every question with its Question ID, linked REQ IDs, type, feasibility badge and expandable detail "
                               "(source, linked requirement statements, impact)."),
            ("Answer in the app  ", "each expanded row has a human-only answer form — Expected Response, Answered By, Answered On, Status "
                                    "(dropdown), optional Resolution Status / Remaining Gap / Follow-up. Partial saves allowed; when every "
                                    "question is answered the completed log registers itself and Run 2 unlocks."),
            ("Excel alternative  ", "download Requirement Clarification Log.xlsx, fill it, upload it — same validation, latest answered log wins."),
            ("Resolution rule  ", "a question counts as Resolved in the RTM only when the answer is filled AND Status is a closed value "
                                  "(Answered / Closed / Resolved / Completed / Clarified / Approved). Answers with Status “Open” show as "
                                  "“Answered — closure pending” in the RTM."),
        ],
    )

    # ---------- step 6 upload completed log ----------
    add_slide(doc, 6, "Upload the completed log", "Validation is strict — precise row-level errors are reported instead of guessing.")
    bullets(
        doc,
        [
            ("Structure check  ", "the header row must match the generated template exactly; logs with a different layout are rejected."),
            ("Provenance check  ", "the _Metadata sheet must match this project and Run 1 (a log from another project cannot be uploaded)."),
            ("Row checks  ", "every question needs a completed row: real answer (blank or [PENDING HUMAN ANSWER] is refused), Answered By/On, Status."),
            ("Order check  ", "rows are matched by Sl No + Req ID — re-sorted rows are detected and refused."),
            ("Optional revised BRD/SRS  ", "upload a new version choosing what it replaces (original preserved). Up to 3 revisions per project; "
                                           "versions tracked as v1…v4; Run 2 always uses the latest."),
        ],
    )

    # ---------- step 7 run 2 ----------
    add_slide(doc, 7, "Run 2 — revalidation", "Applies the human answers and produces the final deliverables in output/run_2/draft/.")
    bullets(
        doc,
        [
            ("Answers applied  ", "clarification outcomes update to Resolved / Answered—closure pending / Open; every requirement keeps its traceability."),
            ("Testability re-checked  ", "only where questions are still open — answered requirements are not re-billed to the AI."),
            ("Revised document  ", "(if supplied) is diffed against the original (sections added/removed/changed), only the new content is re-extracted, "
                                  "and genuinely new requirements get their own quality check."),
            ("Final outputs  ", "final Baseline RTM.xlsx (with the current clarification outcomes and _Legend) and the final clarification log, "
                               "ready for approval."),
        ],
    )

    # ---------- step 8 approval ----------
    add_slide(doc, 8, "Final Review & Approval — Phase 1 complete", "The last human gate; the pipeline never approves on its own.")
    bullets(
        doc,
        [
            ("Review  ", "the final RTM (the _Legend sheet explains every column, including the resolution rule)."),
            ("Approve  ", "requires a reviewer name (attribution) and optional comments. Approval copies the BRD/SRS and "
                          "Baseline RTM_approved.xlsx into output/approved/ with approval_manifest.json — sha256 checksums, decision, reviewer, "
                          "timestamp — and records the decision in review/signoff.md."),
            ("Email notifications  ", "Run 1 completion mails the BA team (To: BAs, CC: others) to update the gap analysis; Run 2 completion "
                                      "mails “approval pending” and approval mails the confirmation — recipients in settings.json, SMTP "
                                      "credentials in config/mail.json (Outlook-ready); signed “Regards, STLC AI Agent”. Best-effort: a mail "
                                      "failure never blocks or undoes anything."),
            ("Request Changes  ", "guided popup — re-upload a corrected Baseline RTM (approving freezes YOUR file) or update "
                                  "clarification answers by Run 2 Question ID (CQ-2-n) right in the app, then Start Run 2 "
                                  "Revalidation; keeps the project open for another round."),
            ("Phase 1 complete  ", "the completion flags (final_output_generated, agent1_execution_completed) switch on — these are the execution "
                                   "gate future STLC phases (test design, execution, reporting) will consume."),
        ],
    )
    note(doc, "Approved outputs are frozen evidence: checksummed, attributed and timestamped — ready for audit or handover.", GREEN)

    # ---------- guarantees ----------
    add_slide(doc, "", "Guarantees & quality bar", "What the agent will and will never do")
    bullets(
        doc,
        [
            ("No invention  ", "requirements come only from uploaded documents, each with a verified source quote."),
            ("Questions only  ", "the clarification log never contains agent-written answers; humans fill every answer field."),
            ("No auto-approval  ", "signoff stays blank until a person decides; approval is attributed and checksummed."),
            ("Traceability  ", "every requirement keeps its document + section; the RTM links REQ ID ↔ clarifications ↔ feasibility ↔ testability."),
            ("Question style  ", "neutral BA-facing questions anchored in the document's own vocabulary, cross-referenced by REQ ID — "
                                "no chat-style “can you attach…” phrasing."),
            ("Context-aware  ", "with a context file, the agent asks focused questions instead of a blind checklist."),
            ("Verified  ", "364 offline unit tests (no tokens spent) + engine stage timing logs under logs/."),
        ],
    )

    out = Path(__file__).parent / "STLC_AI_Agent_Phase1_Deck.docx"
    doc.save(str(out))
    print("saved:", out)


if __name__ == "__main__":
    build()
