.PHONY: help install install-dev build up down logs test lint type-check load-test clean

help:
	@echo "Dummy Game Lobby - Available commands:"
	@echo ""
	@echo "  make install        Install production dependencies"
	@echo "  make install-dev    Install dev dependencies"
	@echo "  make build          Build Docker image"
	@echo "  make up             Start services with docker-compose"
	@echo "  make down           Stop services"
	@echo "  make logs           View service logs"
	@echo "  make test           Run unit tests"
	@echo "  make lint           Lint code with flake8"
	@echo "  make type-check     Type check with mypy"
	@echo "  make load-test      Run load test (50 concurrent users)"
	@echo "  make clean          Stop services and remove volumes"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt -r requirements-dev.txt

build:
	docker build -t dummy-game-lobby:latest .

up:
	docker compose up --build -d
	@echo "✓ Services started. API: http://localhost:8000"

down:
	docker compose down

logs:
	docker compose logs -f app

test:
	pytest tests/ -v

lint:
	flake8 app tests load_test.py --max-line-length=120

type-check:
	mypy app --ignore-missing-imports

load-test: up
	sleep 2
	python load_test.py

clean:
	docker compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete
