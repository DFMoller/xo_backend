# XO Backend - Multiplayer Noughts & Crosses

A FastAPI-based multiplayer Tic-Tac-Toe game with real-time WebSocket support.

## Features

- User authentication with JWT tokens
- Real-time gameplay using WebSockets
- PostgreSQL or SQLite database support
- RESTful API for game management

## Development Setup

1. Install dependencies:
   ```bash
   uv sync
   ```

2. Configure environment:
   ```bash
   cp .env.example .env
   # Edit .env to use SQLite or PostgreSQL
   ```

3. Run database migrations:
   ```bash
   alembic upgrade head
   ```

4. Start the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

## Database Options

### SQLite (Development)
```env
DATABASE_URL=sqlite:///./xo_game.db
```

### PostgreSQL (Production/Devcontainer)
```env
DATABASE_URL=postgresql://postgres:postgres@db:5432/xo_game
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
