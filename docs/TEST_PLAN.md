# Verification checklist

## Backend
- [ ] Register rejects duplicate email and weak/invalid input.
- [ ] Login rejects invalid credentials.
- [ ] User A cannot read/update/delete User B's tasks, projects, notes or habits.
- [ ] Non-admin cannot call `/api/admin/*`.
- [ ] Avatar upload rejects unsupported MIME types and oversized files.
- [ ] Task completion persists across restart.
- [ ] Note autosave persists and updates `updated_at`.
- [ ] Habit completion is idempotent per date.
- [ ] PostgreSQL migrations/schema are verified in staging.

## Frontend
- [ ] All navigation routes render at desktop/tablet/mobile sizes.
- [ ] Empty, loading, error and success states are visible.
- [ ] Create/edit/complete/delete task flows work.
- [ ] Note editing and export work.
- [ ] Profile image upload works.
- [ ] Admin functions are hidden for non-admin users and denied by API.
- [ ] Keyboard navigation and screen-reader labels are checked.
- [ ] No uncaught browser console errors.

## Operations
- [ ] HTTPS and production secrets configured.
- [ ] Database backup/restore tested.
- [ ] Logs, monitoring and error reporting configured.
- [ ] Load test performed with representative task/note volumes.
