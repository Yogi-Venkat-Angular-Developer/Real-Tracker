# Productivity Platform

A self-hostable productivity workspace inspired by common task-management and online-notepad workflows. This repository is an implementation starter with working authentication, task/project/note/habit APIs, avatar uploads, a responsive React UI, and an administrator view.

## Stack
- Frontend: React, TypeScript, Vite
- Backend: FastAPI, SQLAlchemy
- Local database: SQLite (zero-configuration)
- Production database: PostgreSQL via `DATABASE_URL`
- Authentication: JWT bearer tokens
- File uploads: local `uploads/` directory (replace with private object storage for production)

## Requirements
- Node.js 20.19+ (or 22.12+)
- Python 3.11+

## Run locally

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows; use cp on macOS/Linux (loaded automatically on startup)
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### 2. Frontend
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open the Vite URL shown in the terminal (normally http://localhost:5173).

## First administrator
Register a user in the UI. To grant administrator access, stop the backend and run:
```bash
cd backend
python scripts/make_admin.py your-email@example.com
```
Restart the backend and sign in again. Do not expose this helper in a production environment.

## Configuration
Copy `backend/.env.example` to `backend/.env`. Set a unique `SECRET_KEY`, a strong database URL, and appropriate CORS origins before deployment.

Example PostgreSQL URL:
`postgresql+psycopg://app_user:strong_password@localhost:5432/productivity`

## Included functionality
- Register, login, logout (client token removal), current-user profile
- Profile image upload
- Tasks: create, list, update, complete, delete; priority, due date, project association
- Projects: create, list, update, delete
- Notes: create, list, autosave/update, pin, archive, delete
- Habits: create, list, mark today's completion, delete
- Dashboard metrics
- Admin-only user list and account activation/deactivation
- Responsive application shell, global search, theme toggle
- Notebook editor with headings, bold/italic, lists, checklist, autosave, sanitized HTML rendering, word count and export to Markdown
- Calendar, focus timer, statistics and settings views

## Important production hardening still required
This is a runnable foundation, not a claim of production certification. Before public deployment:
1. Configure HTTPS, secure secrets, trusted origins, database backups and object storage.
2. Add email verification, password reset, refresh-token rotation and MFA if required.
3. Add browser push/email delivery providers and a durable scheduler for reminders.
4. Add full recurrence rules, calendar drag-and-drop, collaboration, import/export formats and audit retention policies.
5. Run migrations, security review, accessibility review, load tests and end-to-end tests against your deployment environment.

## Project layout
```text
productivity-platform/
  frontend/        React application
  backend/          FastAPI application
  docs/             architecture and verification checklist
  docker-compose.yml
```
