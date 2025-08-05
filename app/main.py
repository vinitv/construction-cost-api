"""Main FastAPI application."""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
from app.routers import repairs, auth, health
from app.database.connection import create_tables
from app.database.seed_data import seed_repairs_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("Starting up Repair Cost API...")
    
    # Ensure data directory exists for SQLite (local development)
    if os.getenv("DATABASE_URL", "").startswith("sqlite"):
        os.makedirs("data", exist_ok=True)
    
    # Initialize database (handles both SQLite and PostgreSQL)
    try:
        from app.database.migration import ensure_database_initialized
        ensure_database_initialized()
    except Exception as e:
        print(f"❌ Failed to initialize database: {e}")
        # For development, fall back to the old method
        if os.getenv("ENVIRONMENT", "development") == "development":
            create_tables()
            seed_repairs_database()
        else:
            raise
    
    print("Database initialized and ready.")
    yield
    
    # Shutdown
    print("Shutting down Repair Cost API...")

# Create FastAPI app
app = FastAPI(
    title="Home Repair Cost API",
    description="A comprehensive API for estimating home repair costs with regional adjustments",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(repairs.router)
app.include_router(auth.router)
app.include_router(health.router)

@app.get("/", include_in_schema=False)
async def root():
    """Redirect root to docs."""
    return RedirectResponse(url="/docs")

@app.get("/api/v1", include_in_schema=False)
async def api_root():
    """API root endpoint."""
    return {
        "message": "Home Repair Cost API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }

# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return HTTPException(status_code=404, detail="Endpoint not found")

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )