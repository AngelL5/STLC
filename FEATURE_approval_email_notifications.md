# FEATURE — Email notifications (clarification log + Run 2 pending + approval; Outlook / any SMTP)

## Requests

1. "Give me the approval mail notification to be added, and the mail IDs can
   be added in config file" — mail server: Outlook
   (smtp.office365.com:587, STARTTLS).
2. "Before approved also have to send after Run 2 clicked, and the mail have
   to contain approval pending for the particular project, and the regards
   STLC AI Agent, and create a good body and subject for the mail."
3. "Once the clarification log has been created, send email to team members
   as CC and To BA — mail notification that clarification log has been
   created, please update the gap analysis, as body content with project
   name and clarification created timing."

## What was built

Three notifications, all signed `Regards, STLC AI Agent`, showing only the
short project name (no project ID). Each mail is **multipart/alternative —
plain text + HTML**: Outlook renders plain text in a proportional font
where space padding never aligns (her screenshot showed misaligned values),
so the HTML part carries "Project details" as a `<table>` — values align in
any font. Key lines carry subtle color emphasis (amber "Approval Status:
PENDING", green "Baseline RTM APPROVED and frozen"), no `>>> <<<` symbols.

- **Run 1 completed — clarification log created** (sent automatically when
  Run 1 finishes): subject `Clarification Log Created: Please Update the
  Gap Analysis, <Project Name>`. **To: the project's BA members; CC: the
  other team members** (mail IDs from the Project Team card); a project
  without team mails falls back to the globally configured recipients. The
  body asks the BA to update the gap analysis (in the app or the downloaded
  Excel log) and carries the project name, client, clarification-log
  creation time (space-formatted) and the number of clarification
  questions. Greeting takes the name from the To mail ID.
- **Run 2 completed — approval pending** (sent automatically when Run 2
  finishes): subject `Run 2 (Revalidation) Completed: Baseline RTM Pending
  Approval, <Project Name>`. The greeting takes the reviewer's name from
  the configured mail ID (`rajeshwari@neelitech.com` → "Hi Rajeshwari,").
  The mail states `Approval Status: PENDING` for that project and asks the
  reviewer to record the decision (Approve / Request Changes) in the web
  app; a confirmation mail follows on approval. Timestamps render as
  `2026-12-08 15:40:12` (space, not `T`).
- **Approval confirmation** (on APPROVED): subject `Approval Completed:
  Baseline RTM Approved, <Project Name>`; greets the reviewer by name with
  project, client, decision, reviewer, comments, timestamp and the approved
  files **with role labels** ("BRD/SRS (reviewed copy)", "Baseline RTM
  (approved)") and sha256 checksums from `approval_manifest.json`. (Fix:
  file names previously rendered "?" because the manifest key is `file` +
  `role`, not `name`.)

Configuration:

- **Recipients in the config file** — `config/settings.json`:
  ```json
  "webapp": {
    "email_notifications": { "enabled": true, "recipients": ["lead@example.com"] }
  }
  ```
- **Credentials in `config/mail.json`** (her request — one editable config
  file): `smtp_host`, `smtp_port` (587), `smtp_user`, `smtp_password`,
  `smtp_sender`, `smtp_use_tls`. Values there take priority; `.env`
  `SMTP_*` keys remain the fallback. The file contains the password —
  exclude `config/mail.json` when zipping/sharing the project.

## Code

- `src/stlc_agent/webapp/notifications.py` — `build_clarification_message`,
  `build_run2_message` and `build_approval_message` (pure) +
  `send_notification_email` (smtplib + EmailMessage, 10 s timeout,
  STARTTLS/login conditional, optional `to`/`cc` overrides for
  team-addressed mails, never raises).
- `src/stlc_agent/webapp/engine.py` — `RunEngine` gained
  `on_run1_complete` / `on_run2_complete` callbacks (also attachable via
  `set_on_run1_complete` / `set_on_run2_complete`), invoked after the run
  is completed and saved; callback failures are logged and never fail the
  run.
- `src/stlc_agent/webapp/app.py` — `create_app` wires the config-gated
  Run 1 (To BA / CC team) and Run 2 notifiers onto the engine (also
  injected test engines); the Run 1 notifier reads the question count from
  `intermediate/run_1_data.json`.
- `src/stlc_agent/webapp/routers.py` — the approval endpoint attempts the
  send after `record_approval` returns APPROVED, wrapped so nothing can fail
  the approval. `email_sent` / `email_recipients` / `email_error` appear in
  the response only when the feature is configured.

## Best-effort by design

A run completion or an approval is already recorded when the mail runs —
a mail failure can never block, fail or undo either. The UI toasts
"notification sent to N recipient(s)" or the honest error; run mail
failures are logged to the engine log.

## Verification

- `tests/webapp/test_notifications.py` — 29 tests: message content for all
  three mail types (subjects, greeting derived from the mail ID,
  column-aligned plain-text details + HTML `<table>` details, plain
  `Approval Status: PENDING` with no `>>> <<<` decoration, short project
  name, reviewer, checksums, role labels, no "?" names, human-formatted
  timestamps, optional question-count row, `Regards, STLC AI Agent`
  signature), mocked-`smtplib` send (STARTTLS → login → send_message;
  multipart/alternative with both plain + HTML parts; `to`/`cc` overrides
  with fallback to configured recipients), SMTP exception → `sent: False`
  and no raise, **Run 1 completion mails To = BA / Cc = the rest of the
  team** (and the configured recipients when there is no team), **Run 1
  and Run 2 still complete when SMTP raises**, Run 2 completion triggers
  exactly one mail with the pending subject, and the three route-level
  approval tests.
- Suite: **339 tests, OK**.
- **Live (2026-12-08)**: `Default__Mail_Pending_Verify`, `HCL__MailV2`,
  `HCL__MailV3` (plain-text) and `HCL__MailV4` (final plain+HTML format) —
  Run 1 completed, answered in-app, Run 2 completed → engine log
  `Run 2 completion notification mailed to 1 recipient(s)`; then approved →
  API `email_sent: true`, no error. Both mails delivered to
  rajeshwari@neelitech.com via smtp.office365.com.
- **Live, clarification mail (2026-12-08)**: `HCL__MailRun1` (team: BA
  Rajeshwari + PM Arun) — Run 1 completed with 11 questions → engine log
  `Clarification Log notification mailed for HCL__MailRun1 (To: 1, CC: 1)`;
  To rajeshwari@neelitech.com, CC arun@neelitech.com.

## Note

Outlook/O365 often requires an app password or blocks SMTP AUTH for
organizational accounts. The graceful-failure design means the demo still
works: the toast / log reports exactly what happened.
