"""Database connection and setup."""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database URL from environment variable or default
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/repair_costs.db")

def get_engine_config(database_url: str):
    """Get engine configuration based on database type."""
    if database_url.startswith("sqlite"):
        return {
            "connect_args": {"check_same_thread": False},
            "pool_pre_ping": True
        }
    elif database_url.startswith("postgresql"):
        return {
            "pool_size": 20,
            "max_overflow": 0,
            "pool_pre_ping": True,
            "pool_recycle": 300
        }
    else:
        return {"pool_pre_ping": True}

# Create engine with appropriate configuration
engine_config = get_engine_config(DATABASE_URL)
engine = create_engine(DATABASE_URL, **engine_config)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)

def get_database_type():
    """Get the type of database being used."""
    if DATABASE_URL.startswith("sqlite"):
        return "sqlite"
    elif DATABASE_URL.startswith("postgresql"):
        return "postgresql"
    else:
        return "unknown"