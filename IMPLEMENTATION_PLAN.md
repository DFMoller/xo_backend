# Multiplayer Noughts & Crosses - Implementation Plan

## Technology Stack

### Backend (Recommended: FastAPI)
- **Framework**: FastAPI 0.115+
- **Database**: PostgreSQL (or SQLite for development)
- **ORM**: SQLAlchemy 2.0+
- **Authentication**: JWT tokens with `fastapi-users` or custom implementation
- **WebSockets**: FastAPI native WebSocket support
- **Password Hashing**: passlib with bcrypt
- **Migrations**: Alembic

### Frontend Options

**Option A: Simple HTML/JS Client (Recommended for MVP)**
- Pure HTML/CSS/JavaScript
- WebSocket API for real-time updates
- Fetch API for REST endpoints
- Quick to build, easy to upgrade later

**Option B: Modern SPA Framework**
- React/Vue/Svelte
- Better UX and maintainability
- More development time

---

## Database Schema

### Users Table
```sql
users
  - id (UUID, primary key)
  - email (string, unique, indexed)
  - username (string, unique, indexed)
  - hashed_password (string)
  - is_active (boolean, default: true)
  - created_at (timestamp)
  - updated_at (timestamp)
```

### Games Table
```sql
games
  - id (UUID, primary key)
  - player_x_id (UUID, foreign key -> users.id)
  - player_o_id (UUID, foreign key -> users.id)
  - current_turn (enum: 'X', 'O')
  - board_state (JSON or string, 9 characters: '------X-O')
  - status (enum: 'waiting', 'in_progress', 'completed')
  - winner_id (UUID, foreign key -> users.id, nullable)
  - result (enum: 'X_wins', 'O_wins', 'draw', null)
  - created_at (timestamp)
  - updated_at (timestamp)
  - completed_at (timestamp, nullable)
```

### Game Invitations Table (Optional, for async matchmaking)
```sql
game_invitations
  - id (UUID, primary key)
  - from_user_id (UUID, foreign key -> users.id)
  - to_user_id (UUID, foreign key -> users.id)
  - status (enum: 'pending', 'accepted', 'rejected', 'expired')
  - created_at (timestamp)
  - expires_at (timestamp)
```

---

## API Endpoints

### Authentication
- `POST /auth/register` - Create new user account
  - Body: `{email, username, password}`
  - Returns: User object + access token

- `POST /auth/login` - User login
  - Body: `{email, password}` or `{username, password}`
  - Returns: Access token + refresh token

- `POST /auth/logout` - Invalidate tokens (if using token blacklist)
  - Headers: `Authorization: Bearer <token>`

- `GET /auth/me` - Get current user info
  - Headers: `Authorization: Bearer <token>`
  - Returns: User object

### Game Management
- `POST /games` - Create new game
  - Headers: `Authorization: Bearer <token>`
  - Body: `{opponent_user_id}` (optional, for invitations)
  - Returns: Game object

- `GET /games` - List user's games
  - Headers: `Authorization: Bearer <token>`
  - Query params: `?status=in_progress&limit=20&offset=0`
  - Returns: List of games

- `GET /games/{game_id}` - Get game details
  - Headers: `Authorization: Bearer <token>`
  - Returns: Game object with full state

- `POST /games/{game_id}/join` - Join a waiting game
  - Headers: `Authorization: Bearer <token>`
  - Returns: Updated game object

- `DELETE /games/{game_id}` - Forfeit/delete game
  - Headers: `Authorization: Bearer <token>`
  - Only allowed for game participants

### Users
- `GET /users` - List users (for finding opponents)
  - Headers: `Authorization: Bearer <token>`
  - Query params: `?search=username&limit=20`
  - Returns: List of user objects (email hidden except own)

---

## WebSocket Implementation

### Connection
```
WebSocket: /ws/game/{game_id}?token={jwt_token}
```

### Message Types (Client -> Server)

```json
{
  "type": "make_move",
  "position": 4  // 0-8, representing board position
}
```

```json
{
  "type": "ping"
}
```

### Message Types (Server -> Client)

```json
{
  "type": "game_update",
  "game": {
    "id": "uuid",
    "board_state": "---X-----",
    "current_turn": "O",
    "status": "in_progress"
  }
}
```

```json
{
  "type": "game_over",
  "game": {
    "id": "uuid",
    "board_state": "XXXOO----",
    "result": "X_wins",
    "winner_id": "uuid"
  }
}
```

```json
{
  "type": "player_joined",
  "player": {
    "id": "uuid",
    "username": "player2",
    "symbol": "O"
  }
}
```

```json
{
  "type": "error",
  "message": "Invalid move: position already occupied"
}
```

```json
{
  "type": "opponent_disconnected"
}
```

---

## Authentication Flow

1. **Registration**:
   - User submits email, username, password
   - Hash password with bcrypt
   - Create user record
   - Generate JWT access token (15 min expiry) + refresh token (7 day expiry)
   - Return tokens + user object

2. **Login**:
   - Verify credentials
   - Generate new tokens
   - Return tokens + user object

3. **Protected Endpoints**:
   - Client sends `Authorization: Bearer <token>` header
   - FastAPI dependency validates JWT
   - Extract user_id from token
   - Attach user to request context

4. **WebSocket Authentication**:
   - Send token as query parameter: `/ws/game/{game_id}?token={jwt}`
   - Validate token on connection
   - Store user_id with WebSocket connection
   - Verify user is participant in the game

---

## Game Logic

### Board Representation
- String of 9 characters: `"XOXO---X-"`
- Positions 0-8 (top-left to bottom-right, row by row)
- `-` = empty, `X` = player X, `O` = player O

### Win Conditions
Check for three in a row:
- Rows: [0,1,2], [3,4,5], [6,7,8]
- Columns: [0,3,6], [1,4,7], [2,5,8]
- Diagonals: [0,4,8], [2,4,6]

### Game State Machine
1. **waiting** - Created, waiting for second player
2. **in_progress** - Both players joined, game active
3. **completed** - Game finished (win or draw)

### Move Validation
- User is a participant in the game
- Game status is `in_progress`
- It's the user's turn (X or O)
- Position (0-8) is valid
- Position is empty (`-`)

### Move Processing
1. Validate move
2. Update board_state
3. Check for win/draw
4. Update game status and result if game over
5. Switch `current_turn` if game continues
6. Save to database
7. Broadcast update to both players via WebSocket

---

## Project Structure

```
xo_backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app initialization
│   ├── config.py               # Settings (DB URL, JWT secret, etc.)
│   ├── database.py             # SQLAlchemy setup
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py             # User SQLAlchemy model
│   │   └── game.py             # Game SQLAlchemy model
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py             # Pydantic schemas for User
│   │   ├── game.py             # Pydantic schemas for Game
│   │   └── auth.py             # Login/Register request/response schemas
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py             # Dependencies (get_current_user, get_db)
│   │   ├── auth.py             # Auth endpoints
│   │   ├── games.py            # Game CRUD endpoints
│   │   ├── users.py            # User endpoints
│   │   └── websocket.py        # WebSocket handler
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── security.py         # JWT, password hashing
│   │   └── game_logic.py       # Win detection, move validation
│   │
│   └── websocket/
│       ├── __init__.py
│       ├── manager.py          # WebSocket connection manager
│       └── handlers.py         # WebSocket message handlers
│
├── alembic/                    # Database migrations
│   ├── versions/
│   └── env.py
│
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_games.py
│   └── test_game_logic.py
│
├── requirements.txt
├── .env.example
├── .env
├── alembic.ini
└── README.md
```

---

## Development Phases

### Phase 1: Project Setup & Auth (Week 1)
- [x] Initialize FastAPI project structure
- [x] Set up PostgreSQL/SQLite database
- [x] Configure Alembic for migrations
- [x] Create User model
- [x] Implement JWT authentication
- [x] Build auth endpoints (register, login, /me) - logout endpoint not implemented
- [ ] Write tests for auth flow

### Phase 2: Game Models & REST API (Week 1-2)
- [ ] Create Game model
- [ ] Implement game CRUD endpoints
- [ ] Add game listing and filtering
- [ ] Add user listing (for finding opponents)
- [ ] Write core game logic (move validation, win detection)
- [ ] Write tests for game logic and endpoints

### Phase 3: WebSocket Implementation (Week 2)
- [ ] Set up WebSocket connection manager
- [ ] Implement WebSocket authentication
- [ ] Build WebSocket message handlers
- [ ] Add real-time game updates
- [ ] Handle player disconnections gracefully
- [ ] Test WebSocket functionality

### Phase 4: Frontend (Week 3)
- [ ] Choose frontend approach (simple HTML/JS or SPA framework)
- [ ] Build login/register UI
- [ ] Create game lobby (list games, create game, find opponents)
- [ ] Build game board UI
- [ ] Implement WebSocket client connection
- [ ] Handle real-time move updates
- [ ] Add game over UI and play again functionality

### Phase 5: Polish & Deployment (Week 4)
- [ ] Add input validation and error handling
- [ ] Implement rate limiting
- [ ] Add logging and monitoring
- [ ] Write deployment documentation
- [ ] Set up Docker/docker-compose
- [ ] Deploy to cloud provider (Railway, Render, DigitalOcean, AWS)
- [ ] Add SSL/TLS certificates
- [ ] Test production deployment

---

## Optional Enhancements

### Nice-to-Have Features
- [ ] Game history and statistics
- [ ] Leaderboard
- [ ] Game invitations system
- [ ] Chat during games
- [ ] Spectator mode
- [ ] Different board sizes (4x4, 5x5)
- [ ] Rematch functionality
- [ ] User profiles with avatars
- [ ] Email notifications
- [ ] Password reset flow

### Advanced Features
- [ ] Tournament system
- [ ] AI opponent
- [ ] Multiple games simultaneously
- [ ] Mobile app (React Native / Flutter)
- [ ] Social features (friends, challenges)

---

## Dependencies

### Core Backend
```
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
sqlalchemy>=2.0.0
alembic>=1.13.0
psycopg2-binary>=2.9.9  # PostgreSQL (or use asyncpg)
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-jose[cryptography]>=3.3.0  # JWT
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.6
```

### Optional
```
fastapi-users>=13.0.0  # If using pre-built auth
python-dotenv>=1.0.0
pytest>=7.4.0
httpx>=0.24.0  # For testing
pytest-asyncio>=0.21.0
```

---

## Configuration (.env)

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/xo_game
# Or for SQLite during development:
# DATABASE_URL=sqlite:///./xo_game.db

# Security
SECRET_KEY=your-secret-key-here-generate-with-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080

# Server
HOST=0.0.0.0
PORT=8000
```

---

## Testing Strategy

### Unit Tests
- Game logic (win detection, move validation)
- Password hashing and JWT token generation
- Schema validation

### Integration Tests
- Auth endpoints (register, login)
- Game CRUD operations
- User listing and search

### WebSocket Tests
- Connection and authentication
- Message handling
- Game state synchronization
- Disconnect handling

### End-to-End Tests
- Complete game flow from creation to completion
- Multi-user concurrent games

---

## Deployment Options

### Simple Options (Recommended for < 100 users)
1. **Railway** - Easy deployment, PostgreSQL included, WebSocket support
2. **Render** - Free tier available, automatic deployments from Git
3. **DigitalOcean App Platform** - Simple, scalable, good documentation

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app
COPY ./alembic ./alembic
COPY alembic.ini .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/xo_game
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=xo_game
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## Security Considerations

1. **Password Security**
   - Use bcrypt with appropriate cost factor (12+)
   - Enforce password strength requirements

2. **JWT Tokens**
   - Short expiry for access tokens (15 min)
   - Longer expiry for refresh tokens (7 days)
   - Store securely on client (httpOnly cookies or secure storage)

3. **WebSocket Security**
   - Validate JWT on every connection
   - Verify user permissions for game access
   - Rate limit connection attempts

4. **Input Validation**
   - Validate all user inputs with Pydantic
   - Sanitize game moves and positions
   - Prevent SQL injection via ORM

5. **CORS**
   - Configure allowed origins carefully
   - Use credentials: true only if needed

6. **Rate Limiting**
   - Limit auth endpoints (login, register)
   - Limit game creation
   - Limit WebSocket connections per user

---

## Success Metrics

- All endpoints return correct responses
- WebSocket updates arrive within 100ms
- Can handle 10 concurrent games without issues
- 95%+ test coverage
- Successful deployment with HTTPS
- Clean, documented code

---

## Timeline Summary

- **Week 1**: Backend core (auth + game models + REST API)
- **Week 2**: WebSocket real-time functionality
- **Week 3**: Frontend implementation
- **Week 4**: Testing, polish, deployment

**Total**: ~4 weeks for full-featured MVP

For a minimal viable product (just core gameplay), you could complete Phase 1-3 in about 1-2 weeks.
