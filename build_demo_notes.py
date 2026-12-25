"""Builds STLC_AI_Agent_Demo_Speaking_Notes.docx — one page per deck slide,
with what to show, what to say, and likely questions for a live demo.

Run:  python build_demo_notes.py
Out:  STLC_AI_Agent_Demo_Speaking_Notes.docx (project root)
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Inches, Pt, RGBColor

INDIGO = RGBColor(0x4F, 0x46, 0xE5)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
GREEN = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xB4, 0x53, 0x09)


def new_page(doc, tag, title):
    page = doc.add_paragraph()
    page.add_run().add_break(WD_BREAK.PAGE)
    if tag:
        run = page.add_run(f"{tag}   ")
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = INDIGO
        run.font.name = "Calibri"
    head = page.add_run(title)
    head.font.size = Pt(22)
    head.font.bold = True
    head.font.color.rgb = SLATE
    head.font.name = "Calibri"


def label(doc, text, color=INDIGO):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = color
    run.font.name = "Calibri"
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)


def say(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.size = Pt(11.5)
    run.font.italic = True
    run.font.color.rgb = SLATE
    run.font.name = "Calibri"


def bullets(doc, items, size=11.5):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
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


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    section.left_margin = section.right_margin = Inches(0.8)
    section.top_margin = section.bottom_margin = Inches(0.7)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11.5)

    # ---------- cover ----------
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("STLC AI Agent — Demo Speaking Notes")
    r.font.size = Pt(30)
    r.font.bold = True
    r.font.color.rgb = INDIGO
    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t2.add_run("Companion to STLC_AI_Agent_Phase1_Deck.docx — one page per slide")
    r.font.size = Pt(13)
    r.font.italic = True
    r.font.color.rgb = MUTED
    doc.add_paragraph()

    label(doc, "The one-line story to open with")
    say(doc, "“This agent automates STLC Step 1 — Requirement Analysis. It reads the BRD, raises "
             "BA-quality clarification questions, a human answers them in Excel, and it produces the "
             "approved Baseline RTM with full traceability. The AI proposes — humans decide.”")
    label(doc, "Demo principle")
    say(doc, "Show, then say. Every live step below tells you what to click and the exact narration. "
             "The 1–3 minute Run 1 wait is not dead time — that is the pipeline narration moment.")

    # ---------- setup page ----------
    new_page(doc, "BEFORE THE DEMO", "Setup checklist (do this before anyone joins)")
    bullets(doc, [
        ("Check port 8000  ", "is free — the SDLC platform backend also uses it:  netstat -ano | findstr :8000"),
        ("Start the server  ", "fresh (no --reload, so edits need a restart):  python run_webapp.py --port 8000"),
        ("Open  ", "http://localhost:8000 — you should land on the Login page"),
        ("Backup project  ", "keep one already-completed project (e.g. Default__CLaims_12) untouched, so you can "
                             "show approved outputs and the manifest even if a live run is slow"),
        ("Pre-filled log  ", "keep a completed clarification log copy on the desktop for the Run 2 upload step"),
    ])
    label(doc, "Timing guide", GREEN)
    bullets(doc, [
        ("0:00–0:05  ", "login + projects"),
        ("0:05–0:10  ", "documents + context file explanation"),
        ("0:10–0:15  ", "Run 1 submit + pipeline narration while it runs"),
        ("0:15–0:25  ", "clarification review + upload validation"),
        ("0:25–0:30  ", "Run 2 + approval + guarantees close"),
    ])

    # ---------- slide 1 ----------
    new_page(doc, "SLIDE 1 / 12", "Title & scope")
    label(doc, "Say")
    say(doc, "“The app is a FastAPI backend with a React frontend, running locally on port 8000. "
             "The flow is: Login → create Project → upload Documents → Run 1 → human Clarification "
             "Review → upload the answered log → Run 2 → Approval → Phase 1 complete. Only STLC "
             "Step 1 is automated — test design, execution and reporting are deliberately out of scope.”")

    # ---------- slide 2 ----------
    new_page(doc, "SLIDE 2 / 12", "What the app does — the 30-second pitch")
    label(doc, "Say")
    say(doc, "“Two runs, one human loop in between. Run 1: the agent reads the BRD, extracts atomic "
             "requirements — each one must carry a verified source quote — and raises clarification questions. "
             "Then humans answer those questions in Excel; the agent never answers its own questions. Run 2: "
             "it applies the answers, re-checks testability, and generates the final Baseline RTM. Approval "
             "is a human decision recorded with reviewer name and checksums.”")
    label(doc, "Emphasize — the hard rules are your differentiator")
    bullets(doc, [
        ("No invention  ", "every requirement traces to a verified quote"),
        ("No invented answers  ", "answer fields stay [PENDING HUMAN ANSWER] until a human fills them"),
        ("No auto-approval  ", "no code path can approve"),
        ("Inputs frozen  ", "input documents are never modified"),
    ])

    # ---------- slide 3 ----------
    new_page(doc, "SLIDE 3 / 12 — LIVE", "Step 1: Login")
    label(doc, "On screen")
    bullets(doc, [
        "Open http://localhost:8000 — show the redirect to /login",
        "Sign in as  QA  /  Admin@123",
        "Point at the sidebar footer: “Signed in as Tester (QA)” + Logout",
    ])
    label(doc, "Say")
    say(doc, "“Everything is gated. Unauthenticated visits redirect to the login page, and API calls "
             "return 401. Users live in a JSON config with PBKDF2-SHA256 hashed passwords, 200k iterations. "
             "The session is a signed cookie. There is also a toggle to disable the gate for offline demos, "
             "but the default setup here is login-required.”")
    label(doc, "If asked — why is there no password-change UI?", AMBER)
    say(doc, "It is a team tool, not a public website — passwords are changed via CLI:  "
             "PYTHONPATH=src python -m stlc_agent.webapp.auth set-password QA <new-password>")

    # ---------- slide 4 ----------
    new_page(doc, "SLIDE 4 / 12 — LIVE", "Step 2: Projects")
    label(doc, "On screen")
    bullets(doc, [
        "Projects page → New Project → name it (e.g. Demo_Prebilling), client optional",
        "Show the created folder structure and the status badge",
        "Open the Requirement Analysis page — the working surface with stages",
    ])
    label(doc, "Say")
    say(doc, "“Each project is an isolated folder under projects/<client>/<project>. The full folder "
             "structure is created immediately — input, output for run 1 and run 2 drafts, approved output, "
             "intermediate data and logs. Duplicate names are refused, so documents from one project can "
             "never leak into another. The status badge moves from created → run 1 completed → review "
             "completed → completed as we go. The Requirement Analysis page is the working surface — "
             "stages light up as the project progresses.”")

    # ---------- slide 5 ----------
    new_page(doc, "SLIDE 5 / 12 — LIVE", "Step 3: Upload documents")
    label(doc, "On screen")
    bullets(doc, [
        "Drag in a small BRD (.docx) — show the “BRD/SRS present” banner",
        "Point at the separate Agent Context File section",
        "Remove button on a file (files removable until Run 1)",
    ])
    label(doc, "Say")
    say(doc, "“Uploads support DOCX, DOC, PDF, Excel, CSV, text, markdown and screenshots, up to 25 MB "
             "each. Important: uploading never starts the agent — submission is always an explicit click, so "
             "nothing runs by accident. Files can still be removed until Run 1 starts.”")
    say(doc, "“This second box is the Agent Context File — optional project-team guidance: background, "
             "tester focus areas, known gaps, glossary. The agent reads it before raising questions. So it "
             "will NOT ask what the context already answers, and it concentrates questions on the context’s "
             "focus areas. It is never treated as a requirements source — it guides the questioning, it does "
             "not add requirements.”")
    say(doc, "“And if a file is corrupt or unreadable, it is reported honestly in the log — never "
             "silently skipped.”")

    # ---------- slide 6 ----------
    new_page(doc, "SLIDE 6 / 12 — LIVE, CORE MOMENT", "Step 4: Submit Run 1 — narrate while it runs")
    label(doc, "On screen")
    bullets(doc, [
        "Click Run 1 — progress view with live stages appears",
        "This 1–3 minute wait is the pipeline narration window — use it",
    ])
    label(doc, "Say (while it runs)")
    say(doc, "“Five stages. One — read: each document is parsed with format-aware readers — section "
             "headings for Word and markdown, pages for PDF, sheets for Excel. Two — extract: the AI proposes "
             "atomic requirements, but every candidate must carry a source quote that is verified against the "
             "document text. Unverifiable candidates are dropped and reported — never kept. That is the "
             "no-invention rule in code.”")
    say(doc, "“Three — quality analysis: a five-point checklist per requirement — measurable, acceptance "
             "criteria, completeness, consistency, scope — produces the BA-facing clarification questions. "
             "Deterministic checks add exact-duplicate, list-count and numbering findings. Four: feasibility "
             "and testability run in parallel — can each requirement be automated (Yes/No/Maybe) and is it "
             "testable as written (Fully/Partially/Blocked pending clarification). Five: deliverables are "
             "written to output/run_1/draft.”")
    label(doc, "If asked about performance", AMBER)
    say(doc, "“A 125-requirement BRD took about 2.5 minutes; feasibility and testability run "
             "concurrently, and stage timings are logged per run under logs/.”")

    # ---------- slide 7 ----------
    new_page(doc, "SLIDE 7 / 12 — LIVE", "Run 1 deliverables")
    label(doc, "On screen")
    bullets(doc, [
        "Completed run → show the in-app clarifications table",
        "Open output/run_1/draft — the xlsx pair + requirements.json + review files",
    ])
    label(doc, "Say")
    say(doc, "“Three things come out. The Requirement Clarification Log — 19 columns: question IDs in "
             "the format CQ-run-number, linked REQ IDs, source document and section, the question, issue "
             "type, impact if not clarified, automation feasibility — and the answer columns. All answer "
             "columns start as PENDING HUMAN ANSWER — questions only, the agent never fills them.”")
    say(doc, "“The Baseline RTM — 11 columns linking REQ ID to requirement, level, source, category, "
             "clarification IDs, clarification outcome, feasibility verdict, testability and review status — "
             "with a _Legend sheet explaining every column and value. And requirements.json — every "
             "requirement with its verified source quote — that is the audit backbone. The review folder "
             "carries a checklist and a blank signoff.”")

    # ---------- slide 8 ----------
    new_page(doc, "SLIDE 8 / 12 — LIVE", "Step 5: Clarification Review")
    label(doc, "On screen")
    bullets(doc, [
        "Expand 2–3 rows in the in-app table",
        "Fill an answer form live (Expected Response, Answered By, On, Status) and click Save answers",
        "Also show the Excel alternative: download + upload",
    ])
    label(doc, "Say")
    say(doc, "“Questions are visible in-app with expandable detail showing the source quote and linked "
             "requirements. I can answer two ways — directly here in the form: Expected Response, Answered "
             "By, Answered On, Status from the dropdown; partial saves are fine, and once every question "
             "is answered the completed log registers itself and Run 2 unlocks. Or the Excel round-trip: "
             "download, fill the same human columns, upload — same validation either way, latest answered "
             "log wins. The agent never writes these fields.”")
    label(doc, "Highlight — the resolution rule")
    say(doc, "“A question counts as Resolved in the RTM only when the answer is filled AND Status is "
             "set to a closed value — Answered, Closed, Resolved, and so on. If I leave Status at Open with "
             "an answer in place, the RTM honestly says ‘Answered — closure pending’. That wording "
             "is deliberate: an answer alone is not a resolution; Status is the human’s closure "
             "decision.”")

    # ---------- slide 9 ----------
    new_page(doc, "SLIDE 9 / 12 — LIVE", "Step 6: Upload the completed log")
    label(doc, "On screen")
    bullets(doc, [
        "Optional show of strictness: upload the blank log first so validation errors appear",
        "Then upload the pre-filled log — it passes",
    ])
    label(doc, "Say")
    say(doc, "“Validation is strict, with precise row-level errors instead of guessing. Four checks: "
             "structure — the header row must match the generated template exactly; provenance — the "
             "metadata sheet must match this project and Run 1, so a log from another project is refused; "
             "rows — every question needs a completed row: a real answer — blank or PENDING is refused — "
             "plus Answered By, On, and Status; order — rows are matched by serial number and REQ ID, so "
             "re-sorted rows are detected.”")
    say(doc, "“Optionally I can upload a revised BRD — I choose which document it replaces, the "
             "original is preserved, up to 3 revisions tracked as v1 to v4, and Run 2 always uses the "
             "latest.”")

    # ---------- slide 10 ----------
    new_page(doc, "SLIDE 10 / 12 — LIVE", "Step 7: Run 2")
    label(doc, "On screen")
    bullets(doc, ["Submit Run 2 — it is faster than Run 1"])
    label(doc, "Say")
    say(doc, "“Run 2 applies the human answers. Clarification outcomes update to Resolved, Answered — "
             "closure pending, or Open — and every requirement keeps its traceability. Testability is "
             "re-checked only where questions are still open — answered requirements are not re-billed to "
             "the AI. If a revised document was supplied, it is diffed against the original — sections "
             "added, removed, changed — only the new content is re-extracted, and genuinely new "
             "requirements get their own quality check. The final RTM and clarification log land in "
             "output/run_2/draft, ready for approval.”")

    # ---------- slide 11 ----------
    new_page(doc, "SLIDE 11 / 12 — LIVE", "Step 8: Approval — Phase 1 complete")
    label(doc, "On screen")
    bullets(doc, [
        "Final review page → enter reviewer name → Approve",
        "Open output/approved/ and show approval_manifest.json",
    ])
    label(doc, "Say")
    say(doc, "“The last human gate — the pipeline never approves on its own. Approval requires a "
             "reviewer name for attribution, plus optional comments. On approve, the BRD and the approved "
             "Baseline RTM are copied into output/approved together with an approval manifest — SHA-256 "
             "checksums, the decision, the reviewer, the timestamp — and the decision is recorded in the "
             "signoff file. Approved outputs are frozen evidence: checksummed, attributed, timestamped — "
             "ready for audit or handover.”")
    say(doc, "“Request Changes opens a guided popup instead: re-upload a corrected Baseline RTM — "
             "approving then freezes YOUR corrected file as the approved baseline — or update a "
             "clarification answer by its Run 2 Question ID, CQ-2-something, right inside the popup, "
             "then hit Start Run 2 Revalidation. It keeps the project open for another round. On "
             "approval, the completion flags switch on — those are the execution gate that future STLC "
             "phases would consume.”")
    say(doc, "“Email notifications keep the whole team in the loop: when Run 1 creates the "
             "clarification log, the app mails the project's BAs — with the other team members on "
             "CC — asking them to update the gap analysis; when Run 2 completes, it mails that "
             "approval is PENDING for that project; and on approval it mails the confirmation with "
             "the reviewer, decision and checksums — all signed ‘Regards, STLC AI Agent’. Recipients "
             "are configured in the settings file, SMTP credentials in config/mail.json. Sending is "
             "best-effort: a mail failure never blocks or undoes anything — the UI says exactly what "
             "happened.”")

    # ---------- slide 12 ----------
    new_page(doc, "SLIDE 12 / 12", "Guarantees & quality bar — the close")
    label(doc, "Say")
    say(doc, "“To summarize what makes this trustworthy as a QA tool: no invention — requirements come "
             "only from uploaded documents with verified quotes; questions only — the agent never writes "
             "answers; no auto-approval; full traceability — every requirement keeps its document and "
             "section, and the RTM links requirement to clarification to feasibility to testability. "
             "Questions are neutral, BA-facing, anchored in the document’s own vocabulary — no "
             "chat-style phrasing. With a context file, questions are focused instead of a blind checklist. "
             "And the whole thing is backed by 364 offline unit tests that run without spending a single AI "
             "token.”")
    label(doc, "Closing line", GREEN)
    say(doc, "“The principle of the whole system: the AI does the reading, comparing and drafting — "
             "every answer and every approval stays with a human.”")

    # ---------- Q&A page ----------
    new_page(doc, "Q&A", "Likely demo questions & answers")
    table = doc.add_table(rows=1, cols=2)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for cell, text in zip(hdr, ("Question", "Answer")):
        run = cell.paragraphs[0].add_run(text)
        run.font.bold = True
        run.font.size = Pt(11.5)
    qa = [
        ("What if the AI hallucinates a requirement?",
         "It cannot survive — every candidate needs a source quote verified against the document text; "
         "unverifiable ones are dropped and reported."),
        ("Can two people answer different questions?",
         "Yes — Answered By/On is per row in Excel; the log is the collaboration surface."),
        ("What if the BA uploads the wrong file?",
         "Provenance check — the metadata sheet must match this project and Run 1; wrong files are refused "
         "with row-level errors."),
        ("How do you know outputs weren’t edited after approval?",
         "SHA-256 checksums in approval_manifest.json — any post-approval edit breaks the match."),
        ("How long is a run?",
         "1–3 minutes typical; stage timings are logged per run under logs/."),
        ("What model powers it?",
         "The analysis path is model-configurable via settings (currently glm-4.5-air through a relay); "
         "the pipeline itself is model-agnostic."),
        ("Cost per run?",
         "Roughly 8–10 relayed AI calls per Run 1; the 364 unit tests run fully offline."),
        ("How do the email notifications work?",
         "Recipients go in config/settings.json, SMTP credentials in config/mail.json (Outlook-ready). "
         "Run 1 completion mails the project's BAs (team CC'd) to update the gap analysis; Run 2 "
         "completion mails approval-pending and approval mails the confirmation — all best-effort; "
         "a mail failure never blocks anything."),
    ]
    for q, a in qa:
        cells = table.add_row().cells
        run = cells[0].paragraphs[0].add_run(q)
        run.font.bold = True
        run.font.size = Pt(11)
        run2 = cells[1].paragraphs[0].add_run(a)
        run2.font.size = Pt(11)
    for row in table.rows:
        row.cells[0].width = Inches(2.6)
        row.cells[1].width = Inches(4.0)

    out = Path(__file__).parent / "STLC_AI_Agent_Demo_Speaking_Notes.docx"
    doc.save(str(out))
    print("saved:", out)


if __name__ == "__main__":
    build()
