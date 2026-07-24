.PHONY: up down build logs logs-backend logs-frontend test clean install-frontend dev-frontend dev-backend status seed demo help

# Colors
GREEN=\033[0;32m
RED=\033[0;31m
YELLOW=\033[0;33m
NC=\033[0m # No Color

COMPOSE=docker-compose -f infra/docker/docker-compose.yml

help:
	@echo "$(YELLOW)AtomicFlow AI Makefile$(NC)"
	@echo "Available commands:"
	@echo "  $(GREEN)up$(NC)              - Start all services (detached)"
	@echo "  $(GREEN)down$(NC)            - Stop and remove all services"
	@echo "  $(GREEN)build$(NC)           - Build or rebuild services"
	@echo "  $(GREEN)logs$(NC)            - View logs for all services"
	@echo "  $(GREEN)logs-backend$(NC)    - View logs for backend"
	@echo "  $(GREEN)logs-frontend$(NC)   - View logs for frontend"
	@echo "  $(GREEN)status$(NC)          - Check status of all containers"
	@echo "  $(GREEN)test$(NC)            - Run backend tests"
	@echo "  $(GREEN)clean$(NC)           - Clean up all containers, volumes, and networks"
	@echo "  $(GREEN)seed$(NC)            - Seed the skill registry"
	@echo "  $(GREEN)demo$(NC)            - Run the demo script"
	@echo "  $(GREEN)dev-backend$(NC)     - Run backend locally outside docker"
	@echo "  $(GREEN)dev-frontend$(NC)    - Run frontend locally outside docker"
	@echo "  $(GREEN)install-frontend$(NC)- Install frontend dependencies"

up:
	@echo "$(GREEN)Starting AtomicFlow AI services...$(NC)"
	$(COMPOSE) up -d

down:
	@echo "$(YELLOW)Stopping services...$(NC)"
	$(COMPOSE) down

build:
	@echo "$(GREEN)Building services...$(NC)"
	$(COMPOSE) build

logs:
	$(COMPOSE) logs -f

logs-backend:
	$(COMPOSE) logs -f backend

logs-frontend:
	$(COMPOSE) logs -f frontend

status:
	@echo "$(GREEN)Container Status:$(NC)"
	$(COMPOSE) ps

test:
	@echo "$(GREEN)Running backend tests...$(NC)"
	$(COMPOSE) exec backend pytest

clean:
	@echo "$(RED)Cleaning up everything (containers, volumes, orphans)...$(NC)"
	$(COMPOSE) down -v --remove-orphans

seed:
	@echo "$(GREEN)Seeding skills...$(NC)"
	python scripts/seed_skills.py

demo:
	@echo "$(GREEN)Running demo scenario...$(NC)"
	python scripts/run_demo.py

dev-backend:
	@echo "$(GREEN)Starting local backend dev server...$(NC)"
	cd backend && uvicorn app.main:app --reload

dev-frontend:
	@echo "$(GREEN)Starting local frontend dev server...$(NC)"
	cd frontend && npm run dev

install-frontend:
	@echo "$(GREEN)Installing frontend dependencies...$(NC)"
	cd frontend && npm install
