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