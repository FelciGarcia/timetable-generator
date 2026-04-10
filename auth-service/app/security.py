from datetime import datetime, timedelta
from typing import Optional
from models import UserRole
from jose import jwt
from fastapi import HTTPException, status
import secrets
import hashlib
import hmac

# Configuration
SECRET_KEY = secrets.token_urlsafe(32)  # In production, use environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing using SHA-256
def _hash_password(password: str, salt: str = None) -> tuple:
    """Hash password with SHA-256"""
    if salt is None:
        salt = secrets.token_hex(16)
    
    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000  # iterations
    )
    
    return password_hash.hex(), salt

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    try:
        # Extract salt from stored hash (format: hash:salt)
        if ':' not in hashed_password:
            return False
        
        stored_hash, salt = hashed_password.split(':', 1)
        computed_hash, _ = _hash_password(plain_password, salt)
        
        return hmac.compare_digest(stored_hash, computed_hash)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    """Generate password hash"""
    password_hash, salt = _hash_password(password)
    return f"{password_hash}:{salt}"

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        
        if username is None or role is None:
            return None
        
        return {"username": username, "role": role}
    except JWTError:
        return None

def authenticate_user(database, username: str, password: str) -> Optional[dict]:
    """Authenticate user credentials"""
    user = database.get_user_by_username(username)
    if not user:
        return None
    
    password_hash = database.get_user_password_hash(username)
    if not password_hash:
        return None
    
    if not verify_password(password, password_hash):
        return None
    
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role
    }

def get_current_user_token_data(token: str) -> Optional[dict]:
    """Extract and validate current user from token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = verify_token(token)
        if payload is None:
            raise credentials_exception
        
        return payload
    except JWTError:
        raise credentials_exception
