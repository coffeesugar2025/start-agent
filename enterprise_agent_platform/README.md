# Enterprise Agent Platform

An enterprise-grade AI Agent platform.

## Tech Stack

- Python 3.12
- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL
- Alembic
- pytest
- Docker

## Project Structure

- app/api: API routes
- app/core: Configuration and logging
- app/database: Database models and sessions
- app/repositories: Database access
- app/services: Business logic
- app/schemas: API schemas
- tests: Automated tests
- migrations: Database migrations

## Local Development

### 1. Install dependencies

```bash
uv sync
```
### 2,Start PostgreSQL

```bash
docker compose up -d postgres
```

### 3,Initialize database migration

```bash
uv run alembic revision --autogenerate -m "create tenants table"
uv run alembic upgrade head
```
### 4,Tests
```bash
uv run pytest -v
```
### 5,Code Quality
```bash
uv run ruff check .
uv run ruff format .
```
### 6,项目后端启动
```bash
uv run uvicorn app.main:app --reload
```