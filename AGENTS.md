# Repository Guidelines

## Project Structure
- `src/main.py` — FastAPI application entrypoint
- `src/api/` — API routes, request/response models, auth middleware
- `src/agent/` — Azure OpenAI client wrapper
- `src/config.py` — Pydantic Settings (reads from environment / `.env`)
- `tests/` — pytest test suite
- `infra/` — Azure deployment scripts

## Build, Test, and Development Commands
- `pip install -r requirements.txt` — install dependencies
- `uvicorn src.main:app --reload` — run local dev server
- `pytest tests/` — run tests
- `docker compose up --build` — run via Docker

## Coding Style
- Python 3.12, FastAPI conventions
- `snake_case` for functions/variables, `PascalCase` for classes
- Use Pydantic models for all request/response schemas
- Keep business logic in `src/agent/`, HTTP concerns in `src/api/`

## Configuration
- All config via environment variables (see `.env.example`)
- Never commit `.env` or real API keys
