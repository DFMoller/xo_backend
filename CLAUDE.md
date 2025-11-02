# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a real-time multiplayer Noughts & Crosses (Tic-Tac-Toe) backend built with FastAPI. The project supports both SQLite (development) and PostgreSQL (production) databases, uses JWT authentication, and will implement WebSocket-based real-time gameplay.

See `IMPLEMENTATION_PLAN.md` for detailed architecture, API specifications, and development phases.

## Development Commands

**Package Management (using uv):**
```bash
uv sync                    # Install all dependencies
uv sync --extra dev        # Install dev dependencies (pytest, ruff, httpx)
uv run <command>           # Run command in virtual environment
```

**Database Migrations:**
```bash
uv run alembic revision --autogenerate -m "description"  # Create migration
uv run alembic upgrade head                               # Apply migrations
uv run alembic downgrade -1                               # Rollback one migration
```

**Running the Server:**
```bash
uv run uvicorn app.main:app --reload                      # Development server with auto-reload
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000   # Production-style server
```

**Testing:**
```bash
uv run pytest                           # Run all tests
uv run pytest tests/test_auth.py        # Run specific test file
uv run pytest -v -s                     # Verbose with stdout
```

**Linting:**
```bash
uv run ruff check .                     # Check for issues
uv run ruff check --fix .               # Auto-fix issues
uv run ruff format .                    # Format code
```

## Architecture Overview

**Database Layer:**
- `app/database.py` - SQLAlchemy engine, Base class, and session management with dual SQLite/PostgreSQL support
- `app/models/` - SQLAlchemy ORM models
- `alembic/` - Database migrations (configured to read DATABASE_URL from app.config.settings)

**API Layer:**
- `app/main.py` - FastAPI app initialization, CORS middleware, router registration
- `app/api/` - API route handlers organized by domain (auth, games, users, websocket)
- `app/api/deps.py` - FastAPI dependencies for database sessions and authentication
- `app/schemas/` - Pydantic models for request/response validation

**Core Business Logic:**
- `app/core/security.py` - JWT token creation/validation, password hashing with bcrypt
- `app/core/game_logic.py` - Game move validation and win detection (to be implemented)
- `app/websocket/` - WebSocket connection management and message handlers (to be implemented)

**Configuration:**
- `app/config.py` - Settings loaded from `.env` using pydantic-settings
- `.env` - Local environment variables (defaults to SQLite, switch to PostgreSQL by changing DATABASE_URL)

## Key Design Patterns

**Authentication Flow:**
1. User credentials validated in `app/api/auth.py`
2. JWT token created with user ID in `sub` claim via `app/core/security.py`
3. Protected endpoints use `get_current_user` dependency from `app/api/deps.py`
4. Dependency extracts user from Bearer token and validates against database

**Database Session Management:**
- `get_db()` dependency yields SQLAlchemy sessions with automatic cleanup
- Test fixtures override this dependency to use in-memory SQLite database

**Model Import Pattern:**
- Alembic's `env.py` imports all models to enable autogenerate
- Add new models to the import section: `from app.models import user, game  # noqa: F401`

## Coding Standards

- **Line length:** 120 characters
- **Docstring style:** numpydoc format with summary starting immediately after `"""`
- **Comments:** All comments must end with periods
- **Type hints:** Required for function signatures
- **Database:** Support both SQLite and PostgreSQL (avoid database-specific features)

## Current Implementation Status

**Phase 1 (Complete):**
- ✅ FastAPI project structure
- ✅ User model and authentication (register, login, /me endpoints)
- ✅ JWT security with bcrypt password hashing
- ✅ Database configured for SQLite/PostgreSQL
- ✅ Alembic migrations

**Phase 2-4 (Pending):**
- Game model and CRUD endpoints
- Game logic (board state, move validation, win detection)
- WebSocket real-time gameplay
- Frontend implementation

Refer to `IMPLEMENTATION_PLAN.md` sections "Database Schema", "API Endpoints", and "WebSocket Implementation" for specifications.
