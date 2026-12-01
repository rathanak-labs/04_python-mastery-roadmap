# 04_19 — Task Management API

**Level:** L2–L3. **Stack:** Python, FastAPI, Pydantic, SQLite then PostgreSQL, pytest.

## Goal
Build an API for users, projects, and tasks, with persistence and server-enforced authorization.

## Prerequisites
Modules 01–15, especially functions, collections, exceptions, typing, tests, SQL, HTTP, and security fundamentals.

## Requirements
- Registration and authentication using a maintained password-hashing library.
- Users create projects/tasks, list/filter/paginate their own resources, update, and delete.
- Every project/task has an owner; every operation enforces ownership server-side.
- Request data is validated at boundaries; database constraints protect invariants.
- Migrations, seed data, and OpenAPI documentation.
- Secrets configured outside source control.

## Suggested structure
```text
app/
  api/
  domain/
  services/
  repositories/
  db/
  settings.py
tests/
migrations/
pyproject.toml
README.md
```

## Acceptance criteria
- [ ] Fresh clone setup and migrations work from README.
- [ ] CRUD and pagination have tests.
- [ ] Invalid payloads return predictable errors.
- [ ] User A cannot read/update/delete User B's resources.
- [ ] Transaction and uniqueness behavior are tested.
- [ ] pytest, lint, and type-check commands are documented.
- [ ] No secrets are committed.

## Stretch
Add audit history and background email. Explain why authentication differs from authorization.
