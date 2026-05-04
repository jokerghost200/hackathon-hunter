"""
Authentication & Security Module for FINAI
JWT tokens, password hashing, access control
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from . import database, schemas

# JWT Configuration
SECRET_KEY = "finai_secret_key_change_in_production_2026"  # TODO: Use env variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/token")

# === PASSWORD UTILS ===

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# === JWT UTILS ===

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Dict:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

# === DEPENDENCIES ===

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(database.SessionLocal)
):
    """Get current user from token"""
    payload = decode_token(token)
    user_id: Optional[int] = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

    user = db.query(database.Customer).filter(database.Customer.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

async def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(database.SessionLocal)
):
    """Get current admin user (for document verification)"""
    payload = decode_token(token)
    user_id: Optional[int] = payload.get("sub")
    admin_flag: bool = payload.get("is_admin", False)

    if not admin_flag:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    user = db.query(database.Customer).filter(database.Customer.id == user_id).first()
    return user

# === DOCUMENT ACCESS CONTROL ===

def can_access_document(user_id: int, document_owner_id: int, is_admin: bool = False) -> bool:
    """
    Check if user can access a document
    - Owner can always access their documents
    - Admins can access all documents
    """
    return user_id == document_owner_id or is_admin

def verify_document_ownership(document_id: int, user_id: int, db: Session) -> bool:
    """Verify that a document belongs to a user"""
    doc = db.query(database.CustomerDocument).filter(
        database.CustomerDocument.id == document_id
    ).first()
    if doc and doc.customer_id == user_id:
        return True
    return False

# === UTILS ===

def generate_api_key() -> str:
    """Generate a secure API key for external integrations"""
    import secrets
    return secrets.token_urlsafe(32)

# For demo purposes, we'll use simple token generation without user system
# In production, integrate with User model

def create_demo_token(customer_id: int) -> str:
    """Create a demo token for a customer (no password required)"""
    payload = {
        "sub": str(customer_id),
        "is_admin": False,
        "type": "demo"
    }
    return create_access_token(payload)

def create_admin_token(admin_id: int) -> str:
    """Create admin token"""
    payload = {
        "sub": str(admin_id),
        "is_admin": True,
        "type": "admin"
    }
    return create_access_token(payload)
