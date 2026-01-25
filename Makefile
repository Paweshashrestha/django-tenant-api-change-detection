.PHONY: help install migrate tenant check-api test lint format clean run

help:
	@echo "Django Multi-Tenant API Framework - Makefile Commands"
	@echo ""
	@echo "Available commands:"
	@echo "  make install          - Install dependencies with uv"
	@echo "  make migrate          - Run database migrations (shared + tenant)"
	@echo "  make tenant           - Create a new tenant (use TENANT=name DOMAIN=domain)"
	@echo "  make check-api        - Check for API changes"
	@echo "  make check-api-notify - Check API changes and send Telegram notifications"
	@echo "  make test             - Run tests"
	@echo "  make lint             - Run linter (ruff)"
	@echo "  make format           - Format code (ruff format)"
	@echo "  make run              - Run development server"
	@echo "  make clean            - Clean Python cache files"
	@echo ""

install:
	uv sync

migrate:
	python manage.py migrate_schemas --shared
	python manage.py migrate_schemas --tenant

tenant:
	@if [ -z "$(TENANT)" ] || [ -z "$(DOMAIN)" ]; then \
		echo "Error: TENANT and DOMAIN are required"; \
		echo "Usage: make tenant TENANT=tenant1 DOMAIN=tenant1.example.com"; \
		exit 1; \
	fi
	python manage.py setup_tenant --schema=$(TENANT) --domain=$(DOMAIN)

check-api:
	python manage.py check_api

check-api-notify:
	python manage.py check_api --notify

test:
	pytest -v

lint:
	ruff check .

format:
	ruff format .

run:
	python manage.py runserver

clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache

