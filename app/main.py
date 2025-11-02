"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth
from app.config import settings

# Create FastAPI app.
app = FastAPI(
    title="XO Backend",
    description="Multiplayer Noughts & Crosses (Tic-Tac-Toe) API",
    version="0.1.0",
    debug=settings.DEBUG,
)

# Configure CORS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers.
app.include_router(auth.router)


@app.get("/")
def root() -> dict[str, str]:
    """Root endpoint.

    Returns
    -------
    dict[str, str]
        Welcome message.
    """
    return {"message": "XO Backend API - Visit /docs for API documentation"}


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint.

    Returns
    -------
    dict[str, str]
        Health status.
    """
    return {"status": "healthy"}
