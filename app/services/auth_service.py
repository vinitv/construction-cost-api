"""Authentication service for API key management."""

import hashlib
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from app.models.auth import APIKey
from app.database.connection import get_db

class AuthService:
    """Service for managing API key authentication."""
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate a new API key."""
        # Generate 32 character random string
        alphabet = string.ascii_letters + string.digits
        api_key = ''.join(secrets.choice(alphabet) for _ in range(32))
        return f"rca_{api_key}"  # prefix for repair cost api
    
    @staticmethod
    def hash_api_key(api_key: str) -> str:
        """Hash an API key for secure storage."""
        return hashlib.sha256(api_key.encode()).hexdigest()
    
    @staticmethod
    def create_api_key(db: Session, name: str) -> tuple[APIKey, str]:
        """Create a new API key and store it in database."""
        # Generate new API key
        api_key = AuthService.generate_api_key()
        key_hash = AuthService.hash_api_key(api_key)
        
        # Create database record
        db_api_key = APIKey(
            key_hash=key_hash,
            name=name,
            created_at=datetime.utcnow(),
            is_active=True,
            rate_limit=1000
        )
        
        db.add(db_api_key)
        db.commit()
        db.refresh(db_api_key)
        
        return db_api_key, api_key
    
    @staticmethod
    def validate_api_key(db: Session, api_key: str) -> Optional[APIKey]:
        """Validate an API key and return the database record if valid."""
        if not api_key or not api_key.startswith("rca_"):
            return None
            
        key_hash = AuthService.hash_api_key(api_key)
        
        # Find the API key in database
        db_api_key = db.query(APIKey).filter(
            APIKey.key_hash == key_hash,
            APIKey.is_active == True
        ).first()
        
        if db_api_key:
            # Update last used timestamp
            db_api_key.last_used = datetime.utcnow()
            db.commit()
            
        return db_api_key
    
    @staticmethod
    def check_rate_limit(db: Session, api_key_record: APIKey) -> bool:
        """Check if API key has exceeded rate limit."""
        # Simple hourly rate limiting
        if not api_key_record.last_used:
            return True
            
        time_since_last_use = datetime.utcnow() - api_key_record.last_used
        
        # For simplicity, we'll implement a basic rate limit
        # In production, you'd want to use Redis or similar for precise rate limiting
        if time_since_last_use < timedelta(hours=1):
            # For now, just return True (no rate limiting implementation)
            # In production: check request count in last hour against rate_limit
            return True
        
        return True
    
    @staticmethod
    def revoke_api_key(db: Session, api_key: str) -> bool:
        """Revoke an API key (mark as inactive)."""
        key_hash = AuthService.hash_api_key(api_key)
        
        db_api_key = db.query(APIKey).filter(
            APIKey.key_hash == key_hash
        ).first()
        
        if db_api_key:
            db_api_key.is_active = False
            db.commit()
            return True
            
        return False