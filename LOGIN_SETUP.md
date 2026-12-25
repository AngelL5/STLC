# Login Page + Pending Notifications — STLC AI Agent Webapp

**Date:** 2026-12-07 (login) · 2026-12-09 (mail-ID login + pending notifications)
**What:** A sign-in page gates the webapp. The login field is the user's
**mail ID**. On sign-in (and on every page load) the app scans all projects for
work pending on that mail — clarification answers for BAs, approvals for
Project Managers — and shows a notification banner listing the projects.

## How it works

- `GET /` (or any page) without a signed-in session → redirects to **`/login`**
- `GET|POST /api/*` without a session → `401 {"detail": "Not authenticated..."}`
- `POST /login` validates **Mail ID + Password** against `config/webapp_users.json`
  (PBKDF2-SHA256 hashes, 200k iterations — no plaintext passwords on disk) and
  issues a signed session cookie (`stlc_session`, 12 h, survives server restarts
  via the persistent secret in `config/.webapp_session_secret`).
- The mail ID is matched case-insensitively against each user's `user_id`
  **or** their optional `email` field — so `raj` (an internal ID with
  `email: raj@corp.com`) and `priya.ba@corp.com` (a mail stored as the ID
  itself) both log in by typing a mail ID.
- `GET|POST /logout` signs out.

## Pending-work notifications

`GET /api/session/pending` → `{"mail": "<signed-in mail>", "pending": [...]}`,
computed live from project state:

| Pending type | Raised when | Visible to |
|---|---|---|
| `clarification` (with question count) | Run 1 completed, clarification review not yet finished | members with role **`ba`** on that project's team |
| `approval` | Run 2 completed, no approval decision recorded | members with role **`project_manager`** on that project's team |

- Team members are added when a project is created (name, role, mail ID);
  mail IDs are stored for notifications only and never shown in the UI.
- A project with **no team mails** belongs to everyone — any signed-in mail
  sees its pending work.
- Empty/blank mail (login disabled) → no pending items, no errors.

In the UI the pending items appear as an amber banner on the Dashboard and
Projects pages ("Pending for you (N)") with an **Open** button per project,
plus a bell chip in the sidebar footer. Nothing is auto-fetched beyond these
two pages' banners; the data is recomputed on each load.

## Registered users

| Mail ID | Password | Display name |
|---|---|---|
| `rajeshwari@neelitech.com` | `Admin@123` | Rajeshwari |
| `arun.pm@neelitech.com` | `Admin@123` | Arun (PM) |
| `QA` | `Admin@123` | Tester (QA) |

**Change passwords** (do this for real use):

```
PYTHONPATH=src python -m stlc_agent.webapp.auth set-password rajeshwari@neelitech.com <new-password>
```

Add another user (the `user_id` can be the mail ID itself — then pending
notifications work for that mail immediately):

```
PYTHONPATH=src python -m stlc_agent.webapp.auth add-user <mail_id> <display_name> <password>
```

For pending notifications the mail must also appear as a team member
(`ba` or `project_manager` role, with that mail ID) on the project — team
members are entered on the **Create Project** form.

List users: `... auth list-users`. All commands edit `config/webapp_users.json`.

## On / off switch

`config/settings.json` → `"webapp": {"require_login": true}`. Set it to
`false` to disable the gate entirely (the code default is `false`, so the
offline CLI pipeline and unit tests are never gated).

## Files

| File | Purpose |
|---|---|
| `src/stlc_agent/webapp/auth.py` | login page (Mail ID + password), credential check incl. mail matching, session + auth middleware, user-management CLI |
| `src/stlc_agent/webapp/pending.py` | `pending_for_mail(store, mail)` — scans projects for clarification/approval work pending on a mail |
| `src/stlc_agent/webapp/routers.py` | `GET /api/session` (now with `email`), `GET /api/session/pending` |
| `src/stlc_agent/webapp/app.py` | one added line: `install_auth(app, settings)` |
| `src/stlc_agent/webapp/settings.py` | `require_login` / `users_file` settings (code defaults keep old behavior) |
| `config/webapp_users.json` | user store (hashed) — gitignored |
| `config/.webapp_session_secret` | auto-generated cookie-signing secret — gitignored |
| `frontend/src/components.jsx` | `PendingBanner` (Dashboard + Projects pages) |
| `frontend/src/App.jsx` | sidebar bell chip "N pending for you" |
| `tests/webapp/test_auth.py` | 15 tests: redirect, 401, bad/unknown credentials, login by mail (email field + mail-as-user-id), logout, gate-disabled |
| `tests/webapp/test_pending_notifications.py` | 9 tests: role scoping (BA vs PM), question counts, cleared on answer/approval, no-team projects, endpoint shape |

## Verified

- Full suite: **364 tests OK** (331 existing — unchanged behavior — + 33 new
  across auth, pending and the earlier Run-2 question-update feature).
- Live on `:8000` (2026-12-09) with a real team project
  (`Pending Notify Live …`, BA `rajeshwari@neelitech.com`, PM
  `arun.pm@neelitech.com`):
  - login by mail → `GET /api/session` returns the mail in `email`
  - after Run 1 (12 questions): BA's `/api/session/pending` shows
    `{"type": "clarification", "questions": 12, …}`; the PM's list is empty
  - after the BA answers in-app: BA's pending is empty
  - after Run 2: the **PM** sees `{"type": "approval", …}`; the BA sees nothing
  - after `APPROVED`: the PM's pending is empty
  - an unregistered mail is rejected at login (`/login?error=invalid`)
- Sidebar footer shows the signed-in user and a **Logout** link; the bell chip
  and the amber banner appear only when something is actually pending.
