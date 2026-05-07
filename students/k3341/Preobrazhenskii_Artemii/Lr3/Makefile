SHELL := /bin/bash

COMPOSE := docker compose --env-file .env -f docker/docker-compose.yml

.PHONY: up down logs shell migrate makemigrations clean

up:
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f

shell:
	$(COMPOSE) exec app sh

migrate:
	$(COMPOSE) exec app alembic upgrade head

makemigrations:
	$(COMPOSE) exec app alembic revision --autogenerate -m "$(MSG)"

clean:
	find app alembic -name '*.pyc' -delete 2>/dev/null || true
	find app alembic -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
