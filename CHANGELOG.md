# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-19

### Added
- Split Django 5 settings (`config/settings/base.py`, `dev.py`, `prod.py`).
- Custom `User` model with `ADMIN`, `STAFF`, and `STUDENT` roles.
- `Student`, `Course`, and `Enrollment` models with timestamps, indexes, and soft-delete on `Student` and `Course`.
- Service layer enforcing duplicate enrollment prevention, course capacity locking, and soft-delete history preservation.
- Management commands: `seed_demo_data` and `ensure_superuser`.
- Versioned REST API under `/api/v1/` with JWT authentication, RBAC permissions, pagination, filtering, search, ordering, normalized error responses, and OpenAPI/Swagger documentation at `/api/docs/`.
- Server-rendered Django template web UI with responsive CSS and Django messages.
- Automated `pytest` test suite with `factory_boy` achieving 93.36% overall coverage and 100% services coverage.
- Production security settings, login rate-limiting via DRF throttling, structured JSON logging, and Bandit/pip-audit CI checks.
- Multi-stage `Dockerfile`, `docker-compose.yml` (with PostgreSQL), GitHub Actions CI/CD workflows, and Render Blueprint (`render.yaml`).
