"""Database migration utilities for cloud deployment."""

import os
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.connection import get_db, get_database_type, engine
from app.database.seed_data import REPAIR_SEED_DATA
from app.models.repair import Repair

def check_database_exists():
    """Check if database tables exist."""
    try:
        with engine.connect() as conn:
            # Try to query the repairs table
            result = conn.execute(text("SELECT COUNT(*) FROM repairs"))
            count = result.scalar()
            return count is not None
    except Exception as e:
        print(f"Database check failed: {e}")
        return False

def migrate_to_postgresql():
    """Migrate data from SQLite to PostgreSQL format if needed."""
    print(f"🔄 Checking database type: {get_database_type()}")
    
    if get_database_type() == "postgresql":
        print("📊 PostgreSQL detected - checking for existing data...")
        
        # Create a session
        db = next(get_db())
        try:
            # Check if repairs table has data
            existing_count = db.query(Repair).count()
            
            if existing_count == 0:
                print("🌱 Seeding PostgreSQL database with repair data...")
                
                # Add repair data
                for repair_data in REPAIR_SEED_DATA:
                    repair = Repair(**repair_data)
                    db.add(repair)
                
                db.commit()
                print(f"✅ Successfully seeded PostgreSQL with {len(REPAIR_SEED_DATA)} repairs.")
            else:
                print(f"📊 PostgreSQL already contains {existing_count} repairs. Skipping seed.")
                
        except Exception as e:
            print(f"❌ Error during PostgreSQL migration: {e}")
            db.rollback()
            raise
        finally:
            db.close()
    
    elif get_database_type() == "sqlite":
        print("📁 SQLite detected - using existing local database.")
    
    else:
        print(f"⚠️ Unknown database type: {get_database_type()}")

def ensure_database_initialized():
    """Ensure database is properly initialized for the current environment."""
    try:
        print("🔧 Initializing database...")
        
        # Import models to ensure they're registered
        from app.models.repair import Repair
        from app.models.auth import APIKey
        
        # Create tables
        from app.database.connection import create_tables
        create_tables()
        
        # Run migration if needed
        migrate_to_postgresql()
        
        print("✅ Database initialization completed.")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        raise