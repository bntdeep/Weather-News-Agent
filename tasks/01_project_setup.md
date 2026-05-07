# Task 01 — Project Setup

## Goal
Initialize the project structure with dependency management, environment configuration, and base settings module.

## Files to create
- `pyproject.toml` — project metadata and build config
- `requirements.txt` — pinned dependencies
- `.env.example` — template for required environment variables
- `src/__init__.py`
- `src/config.py` — Pydantic Settings reading from `.env`
- `src/agents/__init__.py`
- `src/mcp/__init__.py`
- `src/memory/__init__.py`
- `src/graph/__init__.py`
- `evaluation/__init__.py`
- `results/` directory placeholder

## Key decisions
- Use `pydantic-settings` for typed env-var loading
- All secrets come from `.env` (never hardcoded)
- `src/config.py` exposes a single `settings` singleton

## Acceptance criteria
- `python -c "from src.config import settings; print(settings)"` works after `.env` is filled
- No import errors across all `__init__.py` files
