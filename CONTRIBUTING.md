# Contributing

Thank you for contributing to the Student Management System!

## Branch Naming

Use short, descriptive branch names prefixed by type:
- `feat/<short-description>` — new features
- `fix/<short-description>` — bug fixes
- `chore/<short-description>` — tooling, dependencies, CI/CD
- `docs/<short-description>` — documentation updates
- `test/<short-description>` — test additions or refactors

## Commit Messages

This repository follows [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <imperative summary>
```

Examples:
- `feat(api): add enrollment filtering by course`
- `fix(enrollments): handle concurrent capacity checks`
- `test(services): cover soft-deleted course enrollment`
- `docs: update Render deployment steps`

## Before Opening a Pull Request

Run locally and verify everything passes:

```bash
flake8 apps config tests
black --check apps config tests
isort --check-only apps config tests
pytest --cov=apps --cov-report=term-missing --cov-fail-under=80
bandit -r apps config -ll
```
