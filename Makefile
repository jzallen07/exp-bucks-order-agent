.PHONY: help install up down start stop restart logs db db-stop db-shell db-orders db-reset clean clean-all check env app _wait-for-db

# Default target
help:
	@echo "Starbucks AI Order Agent - Available Commands"
	@echo "=============================================="
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install     Install Python dependencies with UV"
	@echo "  make env         Create .env file from template (edit with your API key)"
	@echo ""
	@echo "Service Management:"
	@echo "  make up          Start all services (PostgreSQL + Chainlit app)"
	@echo "  make down        Stop all services and clean up"
	@echo "  make start       Start services without following logs"
	@echo "  make stop        Stop all services (keep data)"
	@echo "  make restart     Restart all services"
	@echo ""
	@echo "Development:"
	@echo "  make app         Run Chainlit app only (assumes DB is running)"
	@echo "  make db          Start PostgreSQL only"
	@echo "  make db-stop     Stop PostgreSQL only"
	@echo "  make logs        Follow Chainlit app logs"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell    Open PostgreSQL shell"
	@echo "  make db-orders   View all orders in database"
	@echo "  make db-reset    Reset database (delete all data)"
	@echo ""
	@echo "Utilities:"
	@echo "  make check       Verify all imports and dependencies"
	@echo "  make clean       Remove Python cache files"
	@echo "  make clean-all   Remove cache files and virtual environment"

# ============================================
# Setup & Installation
# ============================================

install:
	@echo "Installing dependencies with UV..."
	uv sync
	@echo "✓ Dependencies installed"

env:
	@if [ ! -f .env ]; then \
		echo "Creating .env file..."; \
		echo "OPENAI_API_KEY=your_openai_api_key_here" > .env; \
		echo "DATABASE_URL=postgresql+asyncpg://agent:agent_password@localhost:5432/starbucks_agent" >> .env; \
		echo "CHECKPOINT_DB_URL=postgresql://agent:agent_password@localhost:5432/starbucks_agent" >> .env; \
		echo "✓ .env file created - please edit with your OpenAI API key"; \
	else \
		echo ".env file already exists"; \
	fi

# ============================================
# Service Management
# ============================================

up: db _wait-for-db
	@echo "Starting Chainlit app..."
	@echo "✓ Services starting - App will be available at http://localhost:8000"
	uv run chainlit run app.py

down:
	@echo "Stopping all services..."
	-@pkill -f "chainlit run app.py" 2>/dev/null || true
	docker compose down
	@echo "✓ All services stopped"

start: db _wait-for-db
	@echo "Starting Chainlit app in background..."
	@nohup uv run chainlit run app.py > .chainlit.log 2>&1 &
	@echo "✓ Services started - App available at http://localhost:8000"
	@echo "  View logs with: make logs"

stop:
	@echo "Stopping services..."
	-@pkill -f "chainlit run app.py" 2>/dev/null || true
	docker compose stop
	@echo "✓ Services stopped"

restart: stop up

# ============================================
# Development
# ============================================

app:
	@echo "Starting Chainlit app..."
	uv run chainlit run app.py

db:
	@echo "Starting PostgreSQL..."
	@docker compose up -d postgres
	@echo "✓ PostgreSQL container started"

db-stop:
	@echo "Stopping PostgreSQL..."
	docker compose stop postgres
	@echo "✓ PostgreSQL stopped"

logs:
	@if [ -f .chainlit.log ]; then \
		tail -f .chainlit.log; \
	else \
		echo "No log file found. Run 'make start' to start services in background."; \
	fi

_wait-for-db:
	@printf "Waiting for PostgreSQL to be ready"
	@timeout=30; \
	while [ $$timeout -gt 0 ]; do \
		if docker exec bucks-agent-db pg_isready -U agent -d starbucks_agent > /dev/null 2>&1; then \
			printf " ✓\n"; \
			exit 0; \
		fi; \
		printf "."; \
		sleep 1; \
		timeout=$$((timeout - 1)); \
	done; \
	printf " ✗ Timeout!\n"; \
	echo "Error: PostgreSQL failed to start. Check with: docker logs bucks-agent-db"; \
	exit 1

# ============================================
# Database
# ============================================

db-shell:
	@echo "Opening PostgreSQL shell..."
	docker exec -it bucks-agent-db psql -U agent -d starbucks_agent

db-orders:
	@echo "Orders in database:"
	@echo "==================="
	@docker exec bucks-agent-db psql -U agent -d starbucks_agent -c \
		"SELECT id, thread_id, created_at, order_details FROM orders ORDER BY created_at DESC LIMIT 20;"

db-reset:
	@echo "⚠️  This will delete all data. Press Ctrl+C to cancel, or Enter to continue..."
	@read _
	docker compose down -v
	@echo "✓ Database reset complete"

# ============================================
# Utilities
# ============================================

check:
	@echo "Checking dependencies and imports..."
	@uv run python -c "\
from agent import build_graph, create_order; \
from schemas import Drink, DrinkType, Size; \
from models import OrderModel; \
from langchain_openai import ChatOpenAI; \
print('✓ All imports successful')"
	@echo "Checking PostgreSQL connection..."
	@docker exec bucks-agent-db pg_isready -U agent -d starbucks_agent && echo "✓ PostgreSQL is running" || echo "✗ PostgreSQL is not running"

clean:
	@echo "Cleaning Python cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	rm -f .chainlit.log
	@echo "✓ Cache cleaned"

clean-all: clean
	@echo "Removing virtual environment..."
	rm -rf .venv
	@echo "✓ Virtual environment removed"
	@echo "Run 'make install' to reinstall dependencies"

