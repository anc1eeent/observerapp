"""
Security utilities for authentication and authorization.
Handles password hashing, verification, and JSON Web Token (JWT) generation.
"""
import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone

from src.config import settings

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes
MAX_PASSWORD_BYTES = 72

# ==========================================
# PASSWORD HASHING SETUP
# ==========================================

# Configure passlib to use the bcrypt algorithm for hashing passwords
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if len(plain_password.encode('utf-8')) > MAX_PASSWORD_BYTES:
        return False
    else:
        return pwd_context.verify(plain_password, hashed_password)

# ==========================================
# TOKEN GENERATION
# ==========================================

def create_access_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
