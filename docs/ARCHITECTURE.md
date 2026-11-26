# Architecture

## Request flow
React SPA -> FastAPI REST API -> SQLAlchemy repositories/models -> SQLite locally or PostgreSQL in deployment.

## Data ownership
Every user-owned resource has an `owner_id`. API queries scope resources to the authenticated user. Administrator endpoints require the `admin` role. Admin user management exposes account metadata only; private note bodies and task descriptions are not exposed.

## Core entities
- User: email, display name, password hash, role, active state, timezone, avatar path.
- Project: owner, name, description, color.
- Task: owner, optional project, title, description, status, priority, due date.
- Note: owner, title, HTML content, pinned/archive flags, timestamps.
- Habit: owner, name, schedule label, completion date keys.

## Time handling
API accepts ISO-8601 timestamps. Store timestamps as UTC in production and keep each user's IANA timezone in their profile. The UI currently uses browser-local time for date entry and display. A production reminder scheduler must evaluate recurrence in the user's timezone and use idempotency keys to avoid duplicate deliveries.

## Security
Passwords are hashed; protected routes use JWT; resource access is owner-scoped; admin routes use server-side role checks; uploads are constrained by MIME type and size. Add rate limiting, CSRF strategy for cookie auth, email verification, reset flows, malware scanning and object-storage policies before public launch.
