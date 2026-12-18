# Architecture & Design Decisions

This document tracks architectural decisions and resolutions for ambiguous requirements.

## 1. Replacing the legacy `studentmgm/` prototype
- **Decision:** Remove the legacy `studentmgm/` directory (including the tracked `db.sqlite3`) and `MYSQL_CONNECTION_SETUP.md`, and build the clean production-grade layout at the repository root (`config/`, `apps/`, `templates/`, `static/`, `tests/`).
- **Rationale:** The prompt specifies `config/` (split into `base`, `dev`, `prod`) and `apps/` (`accounts`, `students`, `courses`, `enrollments`, `core`), and forbids tracked database files.

## 2. Authentication mechanism for REST API
- **Decision:** Use JWT authentication via `djangorestframework-simplejwt` under `/api/v1/auth/` (`token/`, `token/refresh/`, `token/verify/`, `me/`, `register/`), while keeping Django session authentication enabled for the server-rendered web UI and browsable API.
- **Rationale:** JWT is stateless, well-supported by DRF and Swagger (`drf-spectacular`), and easy to test in CI and Postman.

## 3. Custom User model
- **Decision:** Extend `AbstractUser` with a `role` field (`ADMIN`, `STAFF`, `STUDENT`, default `STUDENT`), plus `created_at` and `updated_at` timestamps. Superusers created via `createsuperuser` default to `ADMIN`.
- **Rationale:** Simple, explicit RBAC that integrates cleanly with Django Admin and DRF permissions.

## 4. Soft-delete semantics
- **Decision:** Implement an abstract `SoftDeleteModel` in `apps/core/models.py` with `is_deleted`, `deleted_at`, a default manager filtering out soft-deleted rows (`objects`), and an `all_objects` manager for historical/admin lookups.
- **Rationale:** Deleting a `Course` or `Student` sets `is_deleted=True` and `deleted_at=now()`, keeping `Enrollment` history intact.

## 5. Error response format
- **Decision:** Use a custom DRF exception handler in `apps/core/exceptions.py` that normalizes error responses to:
  ```json
  {
    "code": "ERROR_CODE",
    "message": "Human-readable summary",
    "details": {}
  }
  ```
- **Rationale:** Consistent machine- and human-readable API errors across validation, auth, permission, and domain errors.

## 6. Database selection
- **Decision:** Use `dj-database-url` to read `DATABASE_URL` from the environment. In `dev` (and tests), default to local SQLite if `DATABASE_URL` is unset. In `prod` and Docker, use PostgreSQL via `DATABASE_URL`.
- **Rationale:** Supports zero-config local quick-start while keeping Docker and Render strictly on PostgreSQL.

## 7. Web UI styling
- **Decision:** Use Django templates with a clean, responsive custom CSS design system (`static/css/main.css`) and zero heavy frontend framework dependencies.
- **Rationale:** Fast, maintainable, server-rendered UI with Django messages for feedback.

## 8. Structured logging
- **Decision:** Provide a JSON log formatter in `apps/core/logging.py` for production and clean structured logs for enrollment actions and API errors.
- **Rationale:** Easy to parse in Render/container log aggregators without extra heavy dependencies.
