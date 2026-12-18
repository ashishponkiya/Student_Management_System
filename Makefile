.PHONY: install run test lint format migrate seed

PYTHON ?= python
MANAGE = $(PYTHON) manage.py

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements-dev.txt

run:
	$(MANAGE) runserver

migrate:
	$(MANAGE) migrate

seed:
	$(MANAGE) seed_demo_data

test:
	$(PYTHON) -m pytest --cov=apps --cov-report=term-missing --cov-fail-under=80

lint:
	$(PYTHON) -m flake8 apps config
	$(PYTHON) -m black --check apps config
	$(PYTHON) -m isort --check-only apps config

format:
	$(PYTHON) -m isort apps config
	$(PYTHON) -m black apps config
