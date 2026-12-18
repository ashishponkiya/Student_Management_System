# Student Management System

[![CI](https://github.com/ashishponkiya/Student_Management_System/actions/workflows/ci.yml/badge.svg)](https://github.com/ashishponkiya/Student_Management_System/actions/workflows/ci.yml)
[![Deploy](https://github.com/ashishponkiya/Student_Management_System/actions/workflows/deploy.yml/badge.svg)](https://github.com/ashishponkiya/Student_Management_System/actions/workflows/deploy.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A production-grade, full-stack **Student and Course Management System** built with **Django 5**, **Django REST Framework**, **PostgreSQL**, **Docker**, **GitHub Actions**, and **Render**. Designed to demonstrate the complete software development lifecycle (SDLC): domain modeling, service-layer architecture, versioned REST API, RBAC, automated testing, security scanning, containerization, and CI/CD.

- **Live Demo:** `https://student-management-system.onrender.com` *(update after connecting Render Blueprint)*
- **Swagger / OpenAPI Docs:** `/api/docs/`
- **ReDoc:** `/api/redoc/`
- **Health Check:** `/health/`

---

## Features

- **Role-Based Access Control (RBAC):** Custom `User` model with `ADMIN`, `STAFF`, and `STUDENT` roles.
- **Student & Course Management:** Timestamps (`created_at`, `updated_at`), soft-delete (preserves enrollment history), search, filtering, and ordering.
- **Enrollment Business Rules (Service Layer):**
  - Prevents duplicate enrollments in the same course.
  - Enforces course capacity using atomic transactions and row-level locking (`select_for_update`).
  - Students can only view/edit their own profile and view their own enrollments.
  - Deleting a course soft-deletes it without removing historical enrollments.
- **Versioned REST API (`/api/v1/`):** JWT auth (`djangorestframework-simplejwt`), normalized error responses (`code`, `message`, `details`), page-number pagination (20/page), and login throttling.
- **Responsive Server-Rendered Web UI:** Login, dashboard, student list/detail, course list/detail, and enrollment management using Django templates and lightweight CSS.
- **Observability & Security:** Structured JSON logging in production, HSTS, secure HttpOnly cookies, CSRF trusted origins, `pip-audit`, and `bandit`.

---

## Architecture

```mermaid
flowchart LR
    Client["Web Browser / API Client"]
    Web["Django 5 + Gunicorn + WhiteNoise"]
    API["DRF /api/v1/ + SimpleJWT + drf-spectacular"]
    Services["Service Layer (enroll_student, soft_delete_course, ...)"]
    DB["PostgreSQL (SQLite in local dev)"]
    CI["GitHub Actions (Lint, Test, Audit, Docker)"]
    Render["Render Web Service + Managed Postgres"]

    Client --> Web
    Client --> API
    Web --> Services
    API --> Services
    Services --> DB
    CI --> Render
```

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.11+, Django 5.2, Django REST Framework |
| Auth | `djangorestframework-simplejwt` (JWT) + Django sessions |
| API Docs | `drf-spectacular` (OpenAPI 3 / Swagger UI / ReDoc) |
| Database | PostgreSQL 16 (Docker & Render); SQLite fallback for local dev |
| Testing | `pytest`, `pytest-django`, `pytest-cov`, `factory_boy` |
| Code Quality | `black`, `isort`, `flake8`, `bandit`, `pip-audit` |
| Serving | Gunicorn + WhiteNoise |
| Containers | Docker (multi-stage, non-root) + Docker Compose |
| CI/CD & Hosting | GitHub Actions + Render Blueprint (`render.yaml`) |

---

## Local Setup

### Option 1: Plain Python

```bash
git clone https://github.com/ashishponkiya/Student_Management_System.git
cd Student_Management_System

python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements-dev.txt
cp .env.example .env

python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Demo accounts created by `seed_demo_data` (default password: `DemoPass123!`, configurable via `--password` or `SEED_DEFAULT_PASSWORD`):
- **Admin:** `admin`
- **Staff:** `prof_smith`, `prof_patel`
- **Students:** `student01` through `student20`

### Option 2: Docker Compose (with PostgreSQL)

```bash
cp .env.example .env
docker compose up --build
```

The entrypoint automatically runs migrations and creates the initial superuser if `DJANGO_SUPERUSER_*` variables are set. Visit `http://localhost:8000`.

---

## Environment Variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `DJANGO_SETTINGS_MODULE` | Yes | `config.settings.dev` | Settings module (`dev` or `prod`) |
| `SECRET_KEY` | Prod | dev fallback | Django cryptographic signing key |
| `DEBUG` | No | `False` | Enable debug mode (never `True` in prod) |
| `DATABASE_URL` | Prod | SQLite in dev | PostgreSQL connection URL |
| `ALLOWED_HOSTS` | Yes | `localhost,127.0.0.1` | Comma-separated allowed hosts |
| `CSRF_TRUSTED_ORIGINS` | Prod | empty | Comma-separated trusted origins (`https://...`) |
| `SECURE_SSL_REDIRECT` | No | `True` (prod) | Redirect HTTP to HTTPS |
| `SECURE_HSTS_SECONDS` | No | `31536000` | HSTS max-age in seconds |
| `DJANGO_SUPERUSER_USERNAME` | No | empty | Auto-created superuser username on boot |
| `DJANGO_SUPERUSER_EMAIL` | No | empty | Auto-created superuser email on boot |
| `DJANGO_SUPERUSER_PASSWORD` | No | empty | Auto-created superuser password on boot |
| `LOG_LEVEL` | No | `INFO` | Application logging level |

---

## Testing & Coverage

```bash
pytest --cov=apps --cov-report=term-missing --cov-fail-under=80
```

Linting & security checks:

```bash
flake8 apps config tests
black --check apps config tests
isort --check-only apps config tests
bandit -r apps config -ll
pip-audit -r requirements.txt
```

Current test suite result: **31 passed**, **93.36% overall coverage**, **100% coverage** on the services layer (`apps/*/services.py`).

---

## REST API Overview

Interactive documentation is available at `/api/docs/` (Swagger UI) and `/api/redoc/` (ReDoc).

| Endpoint | Methods | Access | Description |
| --- | --- | --- | --- |
| `/api/v1/auth/token/` | `POST` | Public (throttled) | Obtain JWT access & refresh tokens |
| `/api/v1/auth/token/refresh/` | `POST` | Public | Refresh access token |
| `/api/v1/auth/register/` | `POST` | Public (throttled) | Register a new `STUDENT` account |
| `/api/v1/auth/me/` | `GET` | Authenticated | Current user profile |
| `/api/v1/users/` | `CRUD` | `ADMIN` only | Manage users and roles |
| `/api/v1/students/` | `CRUD` | Staff/Admin (all), Student (self) | Student profiles (soft-delete) |
| `/api/v1/courses/` | `CRUD` | Read: Auth, Write: Staff/Admin | Courses (soft-delete preserves history) |
| `/api/v1/enrollments/` | `CRUD` | Read: Owner/Staff, Write: Staff/Admin | Enrollments and grading |

---

## CI/CD Pipeline

- **CI (`.github/workflows/ci.yml`):** Runs on pushes and pull requests to `main`/`develop`:
  1. `flake8`, `black --check`, `isort --check-only`
  2. `pytest` with `--cov-fail-under=80`
  3. `pip-audit` and `bandit -ll`
  4. Docker image build check
- **Deploy (`.github/workflows/deploy.yml`):** Runs on `main` after CI succeeds and triggers the Render deploy hook (`RENDER_DEPLOY_HOOK_URL` GitHub secret).

---

## Deployment on Render

1. Push the repository to GitHub (`main` branch).
2. In Render Dashboard, click **New → Blueprint** and select this repository (`render.yaml` provisions the web service and free PostgreSQL database).
3. Set the unsynced environment variables (`DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`).
4. Add `RENDER_DEPLOY_HOOK_URL` as a GitHub repository secret so CI triggers deploys automatically.
5. Verify `/health/`, `/`, `/api/docs/`, and login.

See [docs/DECISIONS.md](docs/DECISIONS.md) for architectural decisions and [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

---

## License

Released under the [MIT License](LICENSE).
