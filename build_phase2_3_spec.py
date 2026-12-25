"""Builds docs/STLC_Phase2_3_TestPlanning_TestDesign_Spec_v1.0.docx — the
planning specification for the next app phases: Phase 2 (Test Planning) and
Phase 3 (Test Design), including phase gating, deliverables, the test case
review & approval matrix, the Request Changes flow and the email
notifications. Planning document only — no phase implementation.

Run:  python build_phase2_3_spec.py
Out:  docs/STLC_Phase2_3_TestPlanning_TestDesign_Spec_v1.0.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

INDIGO = RGBColor(0x4F, 0x46, 0xE5)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
GREEN = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xB4, 0x53, 0x09)
BLUE = RGBColor(0x1A, 0x6E, 0xE0)

HEADER_FILL = "EEF2FF"
SUBFILL = "F8FAFC"


def h(doc, text, level=1, color=None, page_break=False):
    p = doc.add_paragraph()
    if page_break:
        p.add_run().add_break(WD_BREAK.PAGE)
    run = p.add_run(text)
    sizes = {0: 24, 1: 17, 2: 14, 3: 12.5}
    run.font.size = Pt(sizes.get(level, 12))
    run.font.bold = True
    run.font.color.rgb = color or (INDIGO if level <= 1 else SLATE)
    run.font.name = "Calibri"
    p.paragraph_format.space_before = Pt(14 if level <= 1 else 10)
    p.paragraph_format.space_after = Pt(4)
    return p


def para(doc, text, size=11, italic=False, color=None, bold_lead=None):
    p = doc.add_paragraph()
    if bold_lead:
        r = p.add_run(bold_lead)
        r.font.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = SLATE
        r.font.name = "Calibri"
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.italic = italic
    r.font.color.rgb = color or SLATE
    r.font.name = "Calibri"
    return p


def bullets(doc, items, size=11, indent=0):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.3 + 0.3 * indent)
        p.paragraph_format.space_after = Pt(2)
        if isinstance(item, tuple):
            lead, rest = item
            r = p.add_run(lead)
            r.font.bold = True
            r.font.size = Pt(size)
            r.font.color.rgb = SLATE
            r.font.name = "Calibri"
            r2 = p.add_run(rest)
            r2.font.size = Pt(size)
            r2.font.color.rgb = SLATE
            r2.font.name = "Calibri"
        else:
            r = p.add_run(item)
            r.font.size = Pt(size)
            r.font.color.rgb = SLATE
            r.font.name = "Calibri"


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.makeelement(qn("w:shd"), {qn("w:val"): "clear", qn("w:fill"): fill})
    tcPr.append(shd)


def table(doc, headers, rows, widths=None, size=10):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, htext in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(htext)
        r.font.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = SLATE
        r.font.name = "Calibri"
        shade(cell, HEADER_FILL)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(value))
            r.font.size = Pt(size)
            r.font.color.rgb = SLATE
            r.font.name = "Calibri"
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


doc = Document()
for section in doc.sections:
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)

# ---------------- Title ----------------
h(doc, "STLC AI Agent — Phase 2 (Test Planning) & Phase 3 (Test Design)", level=0)
para(doc, "Specification v1.0 · 2026-12-09 · Planning document (no implementation yet)",
     size=12, italic=True, color=MUTED)
para(doc, "")
para(doc, "This document defines what happens after Requirement Analysis is approved: "
          "how Phase 2 (Test Planning) unlocks, everything it must produce, how Phase 3 "
          "(Test Design) unlocks after it, the complete Test Design workflow, the "
          "documents required for test case review and the approval matrix, the "
          "Request Changes flow, and the email notifications — all following the same "
          "patterns the Phase 1 webapp already uses (two-step human gates, review "
          "documents, approval freeze, pending notifications, styled mails).")

h(doc, "Contents", level=2)
bullets(doc, [
    "1. Phase gating model — how each phase unlocks",
    "2. Phase 2 — Test Planning: complete steps and deliverables",
    "3. Phase 3 — Test Design: complete steps and deliverables",
    "4. Test Case review: checklist and Review Log",
    "5. Approval matrix (RACI) and sign-off record",
    "6. Request Changes flow for test artifacts",
    "7. Email notifications (3 mails)",
    "8. Documents list — everything the phases produce",
    "9. Traceability chain and hard rules carried forward",
    "10. App impact (planned UI / storage / API sketch)",
])

# ---------------- 1. Gating ----------------
h(doc, "1. Phase gating model — how each phase unlocks", level=1, page_break=True)

para(doc, "Every phase follows the same state machine Phase 1 already follows. "
          "A phase is a record in project.json with a status, and the app enables "
          "the next phase only when the previous one is APPROVED.")

table(doc,
      ["Phase", "Name", "Unlocked when", "Completed when"],
      [
          ["Phase 1", "Requirement Analysis", "Project created (current behaviour)",
           "Baseline RTM APPROVED and frozen (current behaviour)"],
          ["Phase 2", "Test Planning", "Phase 1 approval decision = APPROVED",
           "Test Plan APPROVED and frozen"],
          ["Phase 3", "Test Design", "Phase 2 (Test Plan) APPROVED",
           "Test Case pack APPROVED and frozen"],
      ],
      widths=[0.8, 1.5, 2.3, 2.4])

h(doc, "Phase status values (project.json → phases section)", level=2)
table(doc,
      ["Status", "Meaning"],
      [
          ["locked", "Previous phase not approved — sidebar item stays disabled ('Planned')"],
          ["in_progress", "Unlocked; work started (documents uploaded / generation run)"],
          ["review_pending", "Draft generated, waiting for human review/approval"],
          ["changes_requested", "Reviewer requested changes — rework cycle running"],
          ["approved", "Human approved; outputs frozen with sha256 manifest (immutable)"],
      ],
      widths=[1.6, 5.4])

h(doc, "UI behaviour", level=2)
bullets(doc, [
    ("Sidebar — ", "the 'Upcoming Phases' items (Test Design, Test Implementation, …) "
     "light up one by one. 'Test Planning' moves above them as an active section the "
     "moment Phase 1 is approved. Locked items keep the 'Planned' badge and a tooltip: "
     "'Complete <previous phase> to unlock'."),
    ("Dashboard pipeline — ", "the per-project pipeline extends from 5 stages to 7: "
     "Upload BRD/SRS → Run 1 → Clarification Review → Run 2 → Human Approval → "
     "Test Plan Approval → Test Case Approval. A stage is done only when the "
     "backend confirms it (same rule as today)."),
    ("Projects table — ", "the 'Current Status' badge continues into the new phases; "
     "a project is 'Requirement Analysis Completed' until its Test Plan is approved, "
     "then 'Test Planning Completed', and so on."),
    ("Pending notifications — ", "new pending types reuse the existing "
     "/api/session/pending mechanism: test-plan review waiting → project's "
     "Project Manager members; test-case review waiting → the reviewer roles in the "
     "approval matrix below."),
])

# ---------------- 2. Phase 2 ----------------
h(doc, "2. Phase 2 — Test Planning: complete steps", level=1, page_break=True)

para(doc, "Objective: turn the approved Requirement Analysis outputs into an "
          "approved Test Plan that scopes and governs all later testing. The agent "
          "drafts from the frozen Phase 1 outputs (never invents); humans review, "
          "complete and approve — exactly the Phase 1 division of labour.")

h(doc, "Step 2.1 — Inputs (attached automatically from Phase 1 frozen outputs)", level=2)
bullets(doc, [
    "Approved Baseline RTM (sha256-verified frozen copy — the single source for scope)",
    "Final Clarification Log with human answers (answers feed test scope decisions)",
    "Approved BRD/SRS copies + supporting and context documents",
    "Project team (PM / BA / Team members with mail IDs — drives approval matrix and mails)",
])

h(doc, "Step 2.2 — Test Planning wizard steps (in the app)", level=2)
table(doc,
      ["#", "Step", "What it produces", "Human / agent split"],
      [
          ["1", "Test Scope",
           "In-scope requirement IDs (from approved RTM), out-of-scope items with "
           "reason, assumptions",
           "Agent pre-fills from RTM; human edits reasons and confirms"],
          ["2", "Test Approach",
           "Test levels (Component / Integration / System / UAT), test types "
           "(functional, negative, boundary, UI, API, regression), design techniques "
           "allowed in Phase 3, automation scope",
           "Agent proposes from requirement types; human approves/edits"],
          ["3", "Entry / Exit criteria",
           "Per test level, e.g. System entry: 'test cases approved, environment "
           "ready, test data loaded'",
           "Agent drafts standard criteria; human tailors"],
          ["4", "Test Environment Plan",
           "Environments (DEV/QA/UAT), browsers/devices/matrix, access, setup owner "
           "and dates",
           "Human-entered (agent cannot know this)"],
          ["5", "Test Data Plan",
           "Data needs per module, source, privacy rule (mask real data), refresh "
           "strategy",
           "Human-entered; agent lists modules from RTM"],
          ["6", "Risk & Mitigation",
           "Product risks (from feasibility/testability findings in the RTM) and "
           "project risks, each with impact × likelihood and mitigation",
           "Agent proposes product risks from Phase 1 findings; human adds project "
           "risks"],
          ["7", "Effort & Schedule",
           "Module-wise effort estimate, milestones, dependencies (traceable to team "
           "members)",
           "Human-entered"],
          ["8", "Roles & Responsibilities",
           "Who prepares / reviews / approves each artifact — seeded from the "
           "approval matrix (§5)",
           "Agent seeds from team; human confirms"],
          ["9", "Defect Management",
           "Severity × priority definitions, defect workflow "
           "(New → Assigned → Fixed → Retest → Closed / Rejected / Deferred), SLA "
           "per severity",
           "Agent drafts standard workflow; human tailors"],
          ["10", "Test Metrics",
           "Coverage %, pass rate, defect density, retest rate — with exit "
           "thresholds per level",
           "Agent drafts; human sets thresholds"],
      ],
      widths=[0.35, 1.35, 2.8, 2.5], size=9.5)

h(doc, "Step 2.3 — Generate the Test Plan document", level=2)
bullets(doc, [
    ("Run — ", "a 'Generate Test Plan' action (one AI-assisted run, same engine "
     "pattern) assembles the ten sections above into the Test Plan document and a "
     "summary shown in-app."),
    ("Format — ", "Test_Plan_<Project>.docx (narrative sections) plus "
     "Test_Plan_Appendix.xlsx (scope list, environment matrix, risk register, "
     "metrics thresholds) — templates under templates/, mirroring the Phase 1 "
     "Excel template system."),
    ("Self-check — ", "the run verifies every in-scope requirement ID exists in the "
     "approved Baseline RTM; any unknown ID is reported, never silently kept "
     "(anti-invention rule)."),
])

h(doc, "Step 2.4 — Review, approval and exit", level=2)
bullets(doc, [
    "Review in-app (sections can be edited like the clarification table) or download → edit → re-upload (validated headers/metadata, same as the clarification log upload gate).",
    "Approval: APPROVED / CHANGES REQUESTED recorded by the approver in the matrix (§5). APPROVED freezes the Test Plan with an approval_manifest.json (sha256 per file) — approved outputs are never overwritten afterwards.",
    "CHANGES REQUESTED opens the guided Request Changes popup (§6).",
    "Exit criteria: Test Plan approved + frozen. Only then does Phase 3 unlock.",
])
bullets(doc, [
    ("Mails — ", "(1) 'Test Plan Generated: Please Review' to the approver(s), CC "
     "team; (2) approval confirmation (same three-mail pattern as §7)."),
], indent=1)

# ---------------- 3. Phase 3 ----------------
h(doc, "3. Phase 3 — Test Design: complete steps", level=1, page_break=True)
para(doc, "Objective: convert every approved requirement into test scenarios and "
          "reviewed, approved, traceable test cases — ending with a frozen "
          "baseline test pack and the final 'test cases generated & approved' mail.")

h(doc, "Step 3.1 — Inputs", level=2)
bullets(doc, [
    "Approved Test Plan (Phase 2 frozen output — defines levels, techniques, scope)",
    "Approved Baseline RTM (requirement IDs, feasibility, testability, clarification outcomes)",
    "Final Clarification Log — human answers become test data and expected-result sources",
    "Context file (if any) — domain rules refine steps and expected results",
])

h(doc, "Step 3.2 — Test Scenario derivation", level=2)
bullets(doc, [
    ("One scenario minimum per approved requirement — ", "scenario ID "
     "TS-<ReqID>-<n> (e.g. TS-R1-2). A scenario states actor + action + expected "
     "outcome in one sentence."),
    ("Coverage report — ", "requirements with zero scenarios are flagged and raised "
     "as review items, exactly like unverifiable requirements in Phase 1 — nothing "
     "is silently dropped."),
    ("Source trace — ", "each scenario carries its requirement ID; the scenario "
     "text must be derivable from the requirement and its clarification answers "
     "(no invention)."),
    ("Deliverable — ", "Test_Scenarios_<Project>.xlsx with a _Coverage sheet: "
     "requirement → scenario count → status."),
])

h(doc, "Step 3.3 — Test Case design (techniques)", level=2)
table(doc,
      ["Requirement / situation", "Technique to apply", "Example"],
      [
          ["Input fields with ranges", "Equivalence Partitioning + Boundary Value Analysis",
           "Leave balance 0–30 days → test -1, 0, 1, 29, 30, 31"],
          ["Business rules combining conditions", "Decision Table",
           "Approval limit × department → each rule column becomes a case"],
          ["Status/workflow driven requirements", "State Transition",
           "Claim draft → submitted → approved/rejected → paid: every edge + invalid edge"],
          ["Error handling / validations", "Negative testing + Error guessing",
           "Invalid mail format, past date, concurrent submission"],
          ["UI requirements", "UI checklist cases", "Field order, mandatory markers, messages"],
          ["API / integration requirements", "Request/response cases", "Valid payload, missing field, wrong type, HTTP codes"],
      ],
      widths=[2.1, 2.3, 2.6], size=9.5)
para(doc, "The agent proposes the technique per requirement (from requirement type "
          "in the RTM) and generates cases; the reviewer confirms or extends — "
          "the technique choice is visible on every test case for review.",
     size=10.5, italic=True, color=MUTED)

h(doc, "Step 3.4 — Test Case template (every column is mandatory)", level=2)
table(doc,
      ["#", "Column", "Rule"],
      [
          ["1", "Sl No", "Sequential per document"],
          ["2", "Test Case ID", "TC-<MODULE>-<###>, e.g. TC-LEAVE-001; never reused after delete"],
          ["3", "Test Case Title", "One line: 'Verify <action> when <condition>'"],
          ["4", "Module", "From the RTM/module grouping"],
          ["5", "Linked Requirement ID", "Must exist in approved Baseline RTM (validated on upload)"],
          ["6", "Linked Scenario ID", "TS-… from Step 3.2 (validated)"],
          ["7", "Priority", "P1 (critical) / P2 (major) / P3 (minor) — justified by requirement criticality"],
          ["8", "Type", "Positive / Negative / Boundary / UI / API / Usability"],
          ["9", "Technique", "EP / BVA / Decision Table / State Transition / Error Guessing / Checklist"],
          ["10", "Precondition", "State + data that must exist before step 1"],
          ["11", "Test Steps", "Numbered, one action per step, reproducible by a new tester"],
          ["12", "Test Data", "Concrete values (or pointer to Test Data Sheet row)"],
          ["13", "Expected Result", "Verifiable outcome per step — no vague 'works fine'"],
          ["14", "Postcondition", "System state after the case (where relevant)"],
          ["15", "Run Type", "Manual / Automation candidate"],
          ["16", "Author", "Name from signed-in user / team member"],
          ["17", "Reviewer", "Filled during review (human-only)"],
          ["18", "Review Status", "Draft / In Review / Approved / Rework (human-only)"],
          ["19", "Review Comments", "Per-case comments from the reviewer (human-only)"],
      ],
      widths=[0.35, 1.7, 5.0], size=9.5)
para(doc, "Human-only columns (17–19 and the review section of 16) follow the "
          "Phase 1 hard rule: the agent never writes review fields — they stay "
          "blank / 'Pending' until a human fills them.",
     size=10.5, italic=True, color=MUTED)

h(doc, "Step 3.5 — Test Data preparation", level=2)
bullets(doc, [
    "Test_Data_<Project>.xlsx: one row per data set — Data ID, module, purpose, linked TC IDs, values, source (requirement / clarification answer / context), privacy flag (masked?).",
    "Answers from the final Clarification Log are the first-choice source for concrete values (they are client-confirmed facts).",
    "Sensitive values must be masked/synthetic; the sheet carries a column proving it.",
])

h(doc, "Step 3.6 — Extended Traceability Matrix (the Phase 3 RTM)", level=2)
bullets(doc, [
    "RTM_TestDesign_<Project>.xlsx — one row per requirement: Requirement ID → short text → clarification outcome → Scenario ID(s) → Test Case ID(s) → case count by type (P/N/B) → coverage status.",
    "Gate: 100% of approved requirements must have ≥1 scenario and ≥1 test case before the review step unlocks; gaps are listed, never hidden.",
    "_Legend sheet explains every column (same pattern as the Baseline RTM legend).",
])

h(doc, "Step 3.7 — Generate → review → rework → approve (the two-run rhythm)", level=2)
bullets(doc, [
    ("Design Run — ", "generates scenarios + test cases + test data + extended RTM "
     "in one pass (AI-assisted, anti-invention: every case traces to an approved "
     "requirement ID and carries its technique)."),
    ("In-app review — ", "the test case table is editable in-app (answer-style "
     "editing) or downloadable as xlsx, edited offline and re-uploaded — the "
     "upload is validated exactly like the clarification log (headers, ID "
     "existence, human-only fields intact)."),
    ("Rework cycle — ", "reviewer marks cases 'Rework' with comments; author "
     "updates; the document version increments; prior versions are retained."),
    ("Approval — ", "the approver records APPROVED / CHANGES REQUESTED (§5). "
     "APPROVED freezes the whole test pack (Test Cases, Scenarios, Test Data, "
     "extended RTM) into approved/ with a sha256 manifest — immutable from then "
     "on, same guarantee as Phase 1."),
])

h(doc, "Step 3.8 — Exit criteria (Phase 3 complete)", level=2)
bullets(doc, [
    "All approved requirements covered: ≥1 scenario and ≥1 test case each (extended RTM shows 100%).",
    "Every test case has concrete steps, data and a verifiable expected result (checklist §4 passed).",
    "All review comments closed; Review Status = Approved for every case.",
    "Approval recorded (decision, approver, date, comments) and outputs frozen.",
    "Final approval mail sent (§7) — Phase 4 (Test Implementation / execution) unlocks.",
])

# ---------------- 4. Review ----------------
h(doc, "4. Test Case review: checklist and Review Log", level=1, page_break=True)

para(doc, "Review happens in two human stages before approval: a peer review "
          "(walkthrough against the checklist) and the approval decision. Both "
          "leave written evidence.")

h(doc, "Review stages", level=2)
table(doc,
      ["Stage", "Who", "Does what", "Evidence produced"],
      [
          ["Self-review", "Author (QA)",
           "Runs the checklist on own cases before submitting",
           "Self-review column tick in the Review Log"],
          ["Peer review", "Peer QA + BA",
           "Walkthrough of every case against the checklist; comments per TC ID; "
           "marks Draft → In Review → Approved/Rework",
           "Test Case Review Log entries"],
          ["Approval", "PM / Test Lead (per matrix)",
           "Final decision on the pack: APPROVED or CHANGES REQUESTED",
           "Approval record + sign-off sheet"],
      ],
      widths=[1.0, 1.4, 2.9, 1.8], size=9.5)

h(doc, "Test Case Review Checklist (each item = Pass / Fail / NA + comment)", level=2)
bullets(doc, [
    "Traceable: linked Requirement ID and Scenario ID exist in the approved Baseline RTM / scenario sheet.",
    "Coverage: scenario fully covered (positive + applicable negative and boundary cases).",
    "Clarity: title states verify-what-when; a new tester can execute without asking questions.",
    "Steps: numbered, one action per step, no implementation details (no code/column names).",
    "Precondition: complete — state and data needed before step 1 are specified.",
    "Test data: concrete values present (or a Test Data Sheet reference); sensitive data masked.",
    "Expected result: concrete and verifiable for every step — no 'works fine' / 'should work'.",
    "Priority: justified against requirement criticality from the RTM.",
    "Technique: design technique recorded and actually used (e.g. BVA really hits the boundaries).",
    "No duplicates: case is not a copy of another case for the same scenario/condition.",
    "Template & naming: TC ID format correct, sheet per module, all mandatory columns filled.",
    "Review fields: Author/Reviewer/Review Status/Review Comments columns present and honest.",
])

h(doc, "Test Case Review Log (one row per reviewed case per cycle)", level=2)
table(doc,
      ["Column", "Content"],
      [
          ["Cycle #", "1, 2, … (increments after every CHANGES REQUESTED round)"],
          ["TC ID", "The reviewed case"],
          ["Reviewer", "Name (from signed-in mail)"],
          ["Checklist result", "Pass / Fail / NA per checklist item (compact codes)"],
          ["Comments", "What to change — mandatory when status is Rework"],
          ["Status", "In Review / Approved / Rework"],
          ["Reviewed On", "Full timestamp"],
          ["Rework closed On", "Filled by author when the fix is submitted (human-only)"],
      ],
      widths=[1.5, 5.5])

# ---------------- 5. Approval matrix ----------------
h(doc, "5. Approval matrix (RACI) and sign-off", level=1, page_break=True)

para(doc, "One matrix per project, seeded from the project team and confirmed "
          "during Test Planning Step 2.2. It defines — for every artifact — who "
          "prepares it, who reviews it, who approves it, and who is informed. "
          "The app uses it to route mails and pending notifications.")

table(doc,
      ["Artifact", "Prepared by (R)", "Reviewed by (A)", "Approved by (sign-off)", "Informed"],
      [
          ["Test Plan (Phase 2)", "QA / Test Engineer", "BA + peer QA", "Project Manager", "Whole team"],
          ["Test Scenario Document", "QA / Test Engineer", "BA + peer QA", "Project Manager", "Whole team"],
          ["Test Case Document", "QA / Test Engineer", "BA + peer QA", "Project Manager / Test Lead", "Whole team"],
          ["Test Data Sheet", "QA / Test Engineer", "BA", "Project Manager", "Whole team"],
          ["Extended RTM (test design)", "QA / Test Engineer", "BA", "Project Manager", "Whole team"],
          ["Review Log & Checklist", "Peer QA (reviewer)", "QA author", "Project Manager", "Whole team"],
      ],
      widths=[1.7, 1.35, 1.15, 1.55, 0.9], size=9.5)

h(doc, "Approval record (what APPROVED means in the app)", level=2)
bullets(doc, [
    "Decision: APPROVED or CHANGES REQUESTED — human action only, never set by code (Phase 1 rule).",
    "Recorded fields: decision, approver name (from signed-in mail), comments, full timestamp, version being approved.",
    "On APPROVED: outputs copied to approved/ with approval_manifest.json (file, role, sha256) — immutable; any later change is a new Request Changes cycle, never an overwrite.",
    "Sign-off sheet (Sign_Off_TestDesign.docx): matrix table above + approval record + frozen file list with checksums — the page a client/lead signs.",
])

h(doc, "Status flow of any artifact", level=2)
para(doc, "Draft → In Review → (Changes Requested → Rework → In Review) → Approved", bold_lead="")
para(doc, "Every transition lists who performed it, when, and why — the same "
          "audit trail the Phase 1 approval record provides.",
     size=10.5, italic=True, color=MUTED)

# ---------------- 6. Request changes ----------------
h(doc, "6. Request Changes flow (test artifacts)", level=1, page_break=True)
para(doc, "Mirrors the Phase 1 guided flow: the approver clicks Request Changes "
          "instead of Approve; the decision is recorded and a guided popup walks "
          "the change cycle.")

table(doc,
      ["Step", "Action", "Detail"],
      [
          ["1", "Choose the artifact", "Test Cases / Test Scenarios / Test Data / Extended RTM"],
          ["2", "Enter the item ID(s)", "TC-LEAVE-003 style IDs (bare numbers and TS-… accepted — "
           "normalized like the Phase 1 CQ-ID input)"],
          ["3", "Comments per ID", "What must change — becomes a Review Log row automatically"],
          ["4", "Author updates", "In-app editing of the specific cases OR download xlsx → edit → "
           "re-upload (headers/IDs/human-only fields validated)"],
          ["5", "Regenerate pack", "'Re-run Test Design' rebuilds the final documents with the "
           "edits applied; version + cycle increment"],
          ["6", "Re-review", "Reviewer confirms fixes case-by-case in the Review Log"],
          ["7", "Approve", "Approver records APPROVED → pack frozen, final mail sent (§7)"],
      ],
      widths=[0.45, 1.65, 4.9], size=9.5)
bullets(doc, [
    "Failed re-upload keeps the prior version intact (no partial state), same as the Phase 1 RTM correction rule.",
    "Request-changes cycles are unlimited but every cycle is versioned and visible in run history.",
    "Frozen (approved) versions are never modified by any cycle — changes produce a new version.",
])

# ---------------- 7. Mails ----------------
h(doc, "7. Email notifications — Test Design phase", level=1, page_break=True)
para(doc, "The same three-mail rhythm and the same style rules as Phase 1: "
          "greeting taken from the recipient's mail ID, short project name only "
          "(never the project_id), aligned HTML details table + plain-text part, "
          "timestamps with space separator, no decoration symbols, signed "
          "'Regards, STLC AI Agent', no prefix in subjects.")

h(doc, "Mail 1 — Test cases generated (review requested)", level=2)
bullets(doc, [
    ("Trigger — ", "the Design Run completes and the pack enters review."),
    ("Subject — ", "Test Cases Generated: Please Review, <Project Name>"),
    ("To / CC — ", "To: the reviewers from the approval matrix (BA + peer QA "
     "members); CC: the rest of the team. No team mails → configured global "
     "recipients (existing fallback)."),
    ("Body — ", "greeting from the mail ID; 'Test cases have been generated and "
     "are waiting for your review'; Project details table: Project, Client, "
     "Generated time, Modules, Scenarios, Test cases, P1/P2/P3 counts, "
     "Requirement coverage %; request to review in the app (in-app review or "
     "download → re-upload); Regards."),
])

h(doc, "Mail 2 — Changes requested (update required)", level=2)
bullets(doc, [
    ("Trigger — ", "the approver records CHANGES REQUESTED in the Request Changes flow."),
    ("Subject — ", "Changes Requested: Test Case Update Required, <Project Name>"),
    ("To / CC — ", "To: the author (QA member who prepared the pack); CC: reviewers."),
    ("Body — ", "greeting; amber 'Status: CHANGES REQUESTED'; the affected TC IDs "
     "with the reviewer's comments (from the Review Log rows); how to update "
     "(in-app or download → edit → re-upload) and that a re-review follows; "
     "Project details table; Regards."),
])

h(doc, "Mail 3 — Final test cases approved (baseline test pack ready)", level=2)
bullets(doc, [
    ("Trigger — ", "APPROVED recorded — the pack is frozen."),
    ("Subject — ", "Test Cases Approved: Baseline Test Pack Ready, <Project Name>"),
    ("To / CC — ", "To: the approver; CC: whole team."),
    ("Body — ", "greeting; green 'Baseline Test Pack APPROVED and frozen'; "
     "Project details table (Project, Client, Approved time, Decision, "
     "Approver, Comments, Coverage %); approved files with role labels "
     "('Test Cases (approved)', 'Test Scenarios (approved)', 'Test Data "
     "(approved)', 'Extended RTM (approved)') and sha256 checksums from the "
     "manifest; note that Phase 4 (Test Implementation) is now unlocked; Regards."),
])

para(doc, "Pending notifications gain the matching types: 'test case review "
          "waiting' (reviewers) and 'test plan approval waiting' / 'test pack "
          "approval waiting' (Project Manager) — shown in the same amber banner "
          "and sidebar bell chip.",
     size=10.5, italic=True, color=MUTED)

# ---------------- 8. Documents list ----------------
h(doc, "8. Documents list — everything the two phases produce", level=1, page_break=True)

h(doc, "Phase 2 — Test Planning deliverables", level=2)
table(doc,
      ["Document", "Format", "Purpose"],
      [
          ["Test Plan", "DOCX", "The ten planning sections (scope → metrics)"],
          ["Test Plan Appendix (scope list, env matrix, risk register, thresholds)", "XLSX", "Tabular planning data"],
          ["Test Plan approval record + sign-off", "JSON + DOCX sheet", "Audit trail of the approval"],
      ],
      widths=[3.4, 0.9, 2.7], size=9.5)

h(doc, "Phase 3 — Test Design deliverables", level=2)
table(doc,
      ["Document", "Format", "Purpose"],
      [
          ["Test Scenario Document (+ _Coverage sheet)", "XLSX", "Requirement → scenario mapping with coverage status"],
          ["Test Case Document (sheet per module)", "XLSX", "The 19-column test cases from §3.4"],
          ["Test Data Sheet", "XLSX", "Concrete values per case with source and masking flag"],
          ["Extended RTM (test design) + _Legend", "XLSX", "Requirement → scenario → test case traceability, 100% gate"],
          ["Test Case Review Checklist", "XLSX", "Pass/Fail/NA per checklist item per review cycle"],
          ["Test Case Review Log", "XLSX", "Per-case reviewer comments and status per cycle"],
          ["Approval matrix & sign-off sheet", "DOCX", "RACI + approval record + frozen file list"],
          ["Approval manifest", "JSON", "file, role, sha256 of every frozen output"],
      ],
      widths=[3.4, 0.9, 2.7], size=9.5)

para(doc, "Every xlsx follows the Phase 1 conventions: exact header validation on "
          "upload, _Metadata sheet proving project/run on upload, _Legend sheets "
          "where non-obvious columns exist, and human-only columns the agent "
          "never writes.",
     size=10.5, italic=True, color=MUTED)

# ---------------- 9. Traceability + rules ----------------
h(doc, "9. Traceability chain and hard rules carried forward", level=1)

h(doc, "The full chain", level=2)
para(doc, "BRD/SRS source quote → Requirement (REQ ID) → Clarification (CQ ID, "
          "human answer) → Baseline RTM row → Test Scenario (TS ID) → Test Case "
          "(TC ID) → (later: execution result / defect). Every hop is a stored, "
          "validated ID reference — a test case cannot exist without its "
          "requirement, and a requirement cannot disappear from coverage.")
para(doc, "BRD → REQ → CQ → RTM → TS → TC → Execution → Defect",
     size=12, bold_lead="One line: ")

h(doc, "Rules inherited from Phase 1 (unchanged)", level=2)
bullets(doc, [
    ("No invention — ", "scenarios and test cases are generated only from approved "
     "requirements and client-confirmed clarification answers; every case carries "
     "its requirement ID and technique."),
    ("Human-only fields — ", "reviewer, review status, review comments and every "
     "approval decision are typed by humans; generated content never fills them."),
    ("No auto-approval — ", "no code path sets APPROVED; sign-off is a human click "
     "that records who, when and why."),
    ("Frozen outputs are immutable — ", "approved packs get sha256 manifests and "
     "are never modified; later changes are new versions."),
    ("Honest failures — ", "invalid uploads, untraceable IDs and coverage gaps are "
     "reported and block the gate; nothing is silently skipped."),
    ("Email failure never blocks work — ", "a failed mail is logged and surfaced "
     "as a warning; the approval itself always succeeds."),
])

# ---------------- 10. App impact ----------------
h(doc, "10. App impact (planned sketch — not implemented yet)", level=1, page_break=True)

h(doc, "Storage (per project workspace)", level=2)
para(doc, "output/test_plan/{draft,approved}/ · output/test_design/{draft,approved}/ · "
          "input/review_documents/ (test plan / test case uploads land here, same "
          "as the clarification log today) · project.json gains a phases{} section "
          "with per-phase status, versions, approvals and flags.", size=10.5)

h(doc, "API sketch", level=2)
table(doc,
      ["Endpoint", "Purpose"],
      [
          ["GET /api/projects/{id}/phases", "Phase states + what is unlocked (drives sidebar/dashboard)"],
          ["POST /api/projects/{id}/test-plan/run", "Generate the Test Plan draft"],
          ["POST /api/projects/{id}/test-design/run", "Design Run: scenarios + cases + data + RTM"],
          ["POST /api/projects/{id}/test-cases/updates", "In-app edits of specific TC IDs (Request Changes authoring)"],
          ["POST /api/projects/{id}/test-cases/upload", "Validated xlsx re-upload (headers, IDs, human-only fields)"],
          ["POST /api/projects/{id}/test-cases/approval", "APPROVED / CHANGES REQUESTED record + freeze"],
          ["GET /api/projects/{id}/test-cases/review-log", "Review Log rows per cycle"],
          ["GET /api/session/pending", "Extended with test-plan / test-case pending types"],
      ],
      widths=[3.0, 4.0], size=9.5)

h(doc, "UI sketch", level=2)
bullets(doc, [
    "Sidebar: 'Test Planning' section appears (active) once Phase 1 is approved; 'Test Design' once the Test Plan is approved; later phases stay 'Planned'.",
    "Each phase gets a wizard mirroring Phase 1: steps down the left, review table in the middle, approval card at the end.",
    "Dashboard: pipeline grows to 7 stages; new stat cards (Scenarios, Test Cases, Coverage %).",
    "Pending banner: new pending rows 'N test case(s) waiting for your review' / 'Test Plan awaiting your approval'.",
])

h(doc, "Open decisions (to confirm before implementation)", level=2)
bullets(doc, [
    "Does Test Planning need an AI run at all, or a human-authored form the agent only assembles into documents?",
    "One combined Test Design run, or separate scenario run → review → case run (two-step, like Phase 1)?",
    "Automation-scope detail level in the Test Plan (tool names or just candidates)?",
    "Client/UAT sign-off as a second approval level in the matrix, or PM-only for now?",
])

out = Path("docs/STLC_Phase2_3_TestPlanning_TestDesign_Spec_v1.0.docx")
out.parent.mkdir(exist_ok=True)
doc.save(out)
print("saved:", out.resolve())
