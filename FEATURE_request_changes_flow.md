# FEATURE — Request Changes guided update flow (Baseline RTM or Clarification Log)

## Request

"When the user clicks for change request, popup one screen and ask for
clarification log or in baseline RTM. If user wants to update in baseline
RTM, ask user to download and change and re-upload here — give baseline
upload option. Otherwise, if user wants to update clarification log, ask
user if they know the question ID: if they know, give the option to enter
question ID — once the question ID is entered the same question can be
displayed on the same screen, and give + or add symbol to add more
questions; if not, give option to upload the complete file again."

Follow-up (same day): "in this stage final approver will see the
requirement clarification run 2 and baseline RTM run 2 only right, need to
give update respected these file questions only knowing but CQ-1-1" — the
Question-ID update must work against the **Run 2** deliverables (`CQ-2-n`
IDs), not Run 1's `CQ-1-n`.

## What was built

Clicking **Request Changes** still records the explicit human decision
(reviewer name required, signoff audit trail unchanged) and then opens a
guided popup with two paths:

1. **Baseline RTM path**
   - Step 1: download link for the run's final `Baseline RTM.xlsx` (top of
     the popup).
   - Step 2: upload the corrected `.xlsx` → `POST /api/projects/{id}/baseline-rtm`
     stores it as the review document `Baseline RTM_reviewer_corrected.xlsx`
     (role `baseline_rtm`; a newer correction replaces an older one — latest
     wins; the run's own outputs are never modified).
   - The approval card then shows a green "Corrected Baseline RTM on file"
     banner. **Approve freezes the corrected file** as the approved
     baseline: `finalize_approved_outputs` gained an optional
     `baseline_rtm_override`, and `approval_manifest.json` records
     `baseline_rtm_source: reviewer-corrected upload (Request Changes flow)`
     plus the corrected file's sha256 — an honest audit trail.
2. **Clarification Log path** — "Do you know the Question ID?"
   - The approver works from the **RUN 2 deliverables** (the final
     Clarification Log with `CQ-2-n` IDs + the Baseline RTM), so this path
     targets the Run 2 questions: a download link for the Run 2 final log
     sits at the top of the branch, and the lookup accepts `CQ-2-3`, a
     plain `3`, or the old `CQ-1-3` spelling (carry-over questions keep
     their Run 1 number — `CQ-2-n` == `CQ-1-n` for them).
   - **Yes:** enter the ID → Find → the question opens inline with the
     full human answer form (Expected Response (BA/Client), Answered
     By/On, Status, Resolution Status). **+ Add** opens more questions;
     unknown IDs get an honest error. **Save answers** uses the in-app
     answers endpoint, which now accepts Run 2 items: the **Run 2 final
     Clarification Log is re-rendered** with the new answers, and for
     carry-over questions the Run 1 dataset is kept consistent — earlier
     human answers from the uploaded log are seeded into it, so a single
     edit at Final Review leaves the Run 1 side complete and Run 2 can
     re-run immediately.
   - **No:** upload the completed log again — the **Run 2 final log or the
     Run 1 log** both work. The file's `_Metadata` sheet identifies the
     run, and validation runs against that run's questions (`run 2` files
     are only accepted after Run 2 completed). A Run 2 upload answers BOTH
     datasets and registers the regenerated Run 1 log as the Run 2 input so
     revalidation starts cleanly.
   - After either sub-path a **Start Run 2 Revalidation** button (in the
     same popup) re-runs Run 2 — the engine already supports re-running
     Run 2 after a completed one when changes were requested — regenerating
     the Baseline RTM with the updated answers; the reviewer then approves
     again.

## Hard rules kept

- The agent never writes answer fields — the popup forms are human-only,
  same as the Clarification Review stage.
- Approval remains an explicit human act; the corrected RTM is a
  human-supplied file, and the manifest says so.
- Never overwrites: the run's outputs are untouched; the approved/ folder
  is written once, guarded, exactly as before.
- Honest failures: non-`.xlsx` and corrupt workbooks are rejected with a
  clear message; a failed re-upload restores the earlier correction.

## Verification

- `tests/webapp/test_changes_flow.py` — 14 offline tests:
  - corrected-RTM path (7): upload refused before Run 2 completes;
    non-`.xlsx` rejected; corrupt workbook rejected ("not a readable Excel
    workbook"); latest-correction-wins with a stable filename; **approve
    freezes the corrected RTM** (approved bytes == corrected bytes, manifest
    `baseline_rtm_source` + corrected sha256); approve without a correction
    uses the run's RTM (no override key); a failed re-upload keeps the prior
    correction.
  - Run 2 question updates (7): `GET /clarifications?run=2` returns `CQ-2-n`
    IDs (Run 1 view stays `CQ-1-n`); answering a NEW run-2 question updates
    the Run 2 final log and leaves Run 1 untouched; a carry-over answer
    updates BOTH logs (with the earlier answers seeded into the Run 1 side,
    in-app log registered); unknown item → 422; a completed **Run 2 final
    log upload is accepted** (`run: 2`) and **Start Run 2 Revalidation
    completes end-to-end**; a run-2 log with a still-pending row is
    rejected 422 (file not kept); a run-2 log before Run 2 completed is
    rejected 409.
- Suite: **353 tests, OK**.
- **Live (2026-12-08, `HCL__MailRun1`)**: answered all 11 clarification
  questions in-app → Run 2 completed → CHANGES REQUESTED recorded →
  downloaded the final RTM, applied a reviewer correction, uploaded via
  `/baseline-rtm` (200) → APPROVED (approval mail sent) → manifest
  `baseline_rtm_source: reviewer-corrected upload (Request Changes flow)`,
  approved `Baseline RTM_approved.xlsx` sha256 == the corrected upload.
- **Live (2026-12-08, `HCL__Run2QID57592`)**: Run 1 (8 questions
  `CQ-1-1…8`) → answered in-app → Run 2 completed (`CQ-2-1…8`) → CHANGES
  REQUESTED → updated `CQ-2-1` in-app at Final Review (message confirms the
  Run 2 final log was updated; downloaded log row 1 shows the new answer) →
  re-uploaded the hand-edited Run 2 final log (`run: 2`, 8 items accepted) →
  **Start Run 2 Revalidation completed**.
