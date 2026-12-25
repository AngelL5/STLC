# FEATURE — Mail-ID login + "pending for you" notifications

**Date:** 2026-12-09

## Request

"i need app login as a mail ID, when ever the login happening the app must
check the same mail ID and it is pending in some steps with some project,
then it has show notification, your clarification / approval pending for
these projects kind of thing"

## What was built

### 1. Login by mail ID

The login field is now the user's **mail ID** (label, placeholder and error
banner updated). `find_user` matches the typed value case-insensitively
against each user's `user_id` **or** their optional `email` field, so both
styles work:

- an internal user ID (`raj`) with `email: raj@corp.com` → type the mail
- a mail ID stored as the user ID itself (`priya.ba@corp.com`) → type the mail

On success the session carries `email`, and `GET /api/session` returns
`{"user_id", "display_name", "email"}`. Registered for her use:
`rajeshwari@neelitech.com` and `arun.pm@neelitech.com` (see LOGIN_SETUP.md).

### 2. Pending-work notifications

New endpoint `GET /api/session/pending` →
`{"mail": "<signed-in mail>", "pending": [...]}`, computed live from project
state by `pending_for_mail` (`src/stlc_agent/webapp/pending.py`):

| Pending type | Raised when | Shown to |
|---|---|---|
| `clarification` (+ question count) | Run 1 completed, clarification review not finished | project's **ba**-role team members |
| `approval` | Run 2 completed, no approval decision | project's **project_manager**-role team members |

Rules:

- Team members + mail IDs are entered on the **Create Project** form
  (Project Manager / BA / Team Member categories). Mails are stored for
  notifications only and never rendered in the UI.
- A project with **no team mails belongs to everyone** — any signed-in mail
  sees its pending work (a solo project is never invisible).
- Unanswered = answer blank or still `[PENDING HUMAN ANSWER]`; the count comes
  from the project's stored run data, and a read failure reports honestly
  (item skipped, never a fake count).
- Empty mail (login disabled / no session) → `{"mail": "", "pending": []}`;
  the endpoint is not gated so the open-app mode behaves exactly as before.

### 3. UI

- **`PendingBanner`** on the Dashboard and Projects pages: amber banner
  "Pending for you (N) · <mail>" with one row per project —
  "N question(s) waiting for your answer" (clarification) or
  "Baseline RTM awaiting your review" (approval) — and an **Open** button
  that navigates to the project workspace.
- **Sidebar bell chip** between the signed-in name and Logout:
  "N pending for you" → links to Projects.
- Both fetch `/api/session/pending` only when a session exists; nothing is
  shown when the list is empty.

## Files

| File | Change |
|---|---|
| `src/stlc_agent/webapp/auth.py` | `find_user` mail matching (user_id or email, casefold); session stores `email`; login page mail wording |
| `src/stlc_agent/webapp/pending.py` | NEW — `pending_for_mail(store, mail)` role-scoped pending scan |
| `src/stlc_agent/webapp/routers.py` | `/api/session` gains `email`; NEW `GET /api/session/pending` |
| `frontend/src/components.jsx` | NEW `PendingBanner` |
| `frontend/src/App.jsx` | sidebar session fetch + bell chip |
| `frontend/src/api.js` | `sessionPending()` |
| `frontend/src/icons.jsx`, `styles.css` | IconBell + banner/chip styles |
| `tests/webapp/test_auth.py` | 15 tests (login by email field, mail-as-user-id, unknown mail, …) |
| `tests/webapp/test_pending_notifications.py` | NEW — 9 tests |

## Verified

- Offline suite: **364 tests OK** (was 353; +6 auth, +9 pending).
- Live on `:8000` (2026-12-09), real project `Pending Notify Live …` with
  BA `rajeshwari@neelitech.com` + PM `arun.pm@neelitech.com`:
  1. login by mail → session shows the mail
  2. Run 1 completed (12 questions) → BA's pending =
     `{"type": "clarification", "questions": 12}`; PM's pending empty
  3. BA answered all 12 in-app → BA's pending empty
  4. Run 2 completed → **PM's** pending = `{"type": "approval"}`; BA's empty
  5. PM recorded APPROVED → PM's pending empty
  6. unregistered mail rejected at login (`/login?error=invalid`)

## Hard rules kept

- No new writes to any project data — pending is **read-only** state.
- Answers and approval stay human-only; the notification only *points* at the
  work, it never performs it.
- Login gate unchanged for offline use: `require_login: false` (code default)
  keeps the CLI pipeline and unit tests ungated.
