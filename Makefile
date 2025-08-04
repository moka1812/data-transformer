# Makefile for FastAPI Data Transformer

.PHONY: help dev setup-env docker-up docker-down docker-up-d lint format isort typecheck check test clean-imports clean

# Show help
help:
	@echo "🚀 Data Transformer API - Available Commands:"
	@echo ""
	@echo "📦 Setup & Docker:"
	@echo "  setup-env    - Create .env file from .env.example"
	@echo "  dev          - Run services with auto env setup"
	@echo "  docker-up    - Start services"
	@echo "  docker-up-d  - Start services in detached mode"
	@echo "  docker-down  - Stop services"
	@echo "  clean        - Clean up containers and .env file"
	@echo ""
	@echo "🔧 Development:"
	@echo "  lint         - Run flake8 linting"
	@echo "  format       - Run black formatting"
	@echo "  isort        - Sort imports"
	@echo "  typecheck    - Run mypy type checking"
	@echo "  check        - Run all code quality checks"
	@echo "  test         - Run tests"
	@echo "  clean-imports - Remove unused imports"
	@echo ""
	@echo "💡 Usage: make <command>"

# Setup environment file
setup-env:
	@if [ ! -f .env ]; then \
		echo "📝 Creating .env file from .env.example..."; \
		cp .env.example .env; \
		echo "✅ .env file created successfully!"; \
		echo "🔐 Remember to update API_KEY in .env file"; \
	else \
		echo "⚠️  .env file already exists. Skipping..."; \
	fi

# Run backend and redis with docker-compose (with env setup)
dev: setup-env
	docker compose up --build

# Run docker-compose up
docker-up: setup-env
	docker compose up --build

# Run docker-compose down
docker-down:
	docker compose down

# Run docker-compose in detached mode
docker-up-d: setup-env
	docker compose up --build -d

# Lint with flake8
lint:
	flake8 .

# Format with black
format:
	black .

# Sort imports with isort
isort:
	isort .

# Type check with mypy
typecheck:
	mypy .

# Run all checks
check: lint format isort typecheck

# Run tests
test:
	PYTHONPATH=. pytest tests

# Remove unused imports
clean-imports:
	autoflake --remove-all-unused-imports --recursive --in-place app/ tests/

# Clean up environment and containers
clean:
	docker compose down -v
	rm -f .env
	echo "🧹 Cleaned up environment and containers"