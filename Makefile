.PHONY: help install dev up down logs test lint format clean

help:
	@echo "Email Automation Platform - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install      - Install dependencies"
	@echo ""
	@echo "Docker:"
	@echo "  make dev          - Start development services"
	@echo "  make down         - Stop all services"
	@echo "  make logs         - View logs from all services"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint         - Run code linters"
	@echo "  make format       - Format code with black"
	@echo "  make type-check   - Run mypy type checking"
	@echo ""
	@echo "Testing:"
	@echo "  make test         - Run all tests"
	@echo "  make test-unit    - Run unit tests only"
	@echo "  make test-cov     - Run tests with coverage"
	@echo ""
	@echo "Database:"
	@echo "  make migrate      - Run database migrations"
	@echo "  make migrate-new  - Create new migration (use MSG='description')"
	@echo ""
	@echo "Cleaning:"
	@echo "  make clean        - Remove build artifacts"

install:
	uv sync

dev:
	docker-compose up -d
	@echo "✅ Development services started"
	@echo "  API: http://localhost:8000"
	@echo "  Docs: http://localhost:8000/docs"
	@echo "  Mailhog: http://localhost:8025"
	@echo "  Flower: http://localhost:5555"

down:
	docker-compose down
	@echo "✅ All services stopped"

logs:
	docker-compose logs -f

lint:
	ruff check src tests
	@echo "✅ Lint checks passed"

format:
	black src tests --line-length 100
	ruff check src tests --fix
	@echo "✅ Code formatted"

type-check:
	mypy src
	@echo "✅ Type checking passed"

test:
	pytest -v
	@echo "✅ All tests passed"

test-unit:
	pytest -v -m unit
	@echo "✅ Unit tests passed"

test-cov:
	pytest --cov=src --cov-report=html
	@echo "✅ Coverage report generated: coverage/index.html"

migrate:
	alembic upgrade head
	@echo "✅ Migrations applied"

migrate-new:
	alembic revision --autogenerate -m "$(MSG)"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".coverage" -delete
	@echo "✅ Cleaned up"
