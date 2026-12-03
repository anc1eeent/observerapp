"""
Pydantic schemas for data validation and serialization.
These models define the shape of requests coming IN (Create/Update) 
and responses going OUT (Response) of our API.
"""
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
from src.users.security import MAX_PASSWORD_BYTES

# ==========================================
# USER SCHEMAS
# ==========================================

def check_password_length(value: str) -> str:
    """Reject passwords longer than bcrypt can hash.

    The limit is in bytes, not characters: a Cyrillic letter takes 2 bytes in UTF-8.
    """
    if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError(f"Password is too long (maximum {MAX_PASSWORD_BYTES} bytes)")
    return value


class UserCreate(BaseModel):
    """Schema for registering a new user."""
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def validate_password_length(cls, value: str) -> str:
        return check_password_length(value)

class UserLogin(BaseModel):
    """Schema for user authentication."""
    username: str
    password: str

class UserPasswordUpdate(BaseModel):
    """Schema for user password update"""
    old_password: str
    new_password: str = Field(min_length=8)

    @field_validator("new_password")
    @classmethod
    def validate_new_password_length(cls, value: str) -> str:
        return check_password_length(value)


class UserProfile(BaseModel):
    """Schema for returning user data 
    (excludes sensitive info like passwords)."""
    id: int
    username: str
    email: Optional[str] = None
    avatar_url: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class UserUpdate(BaseModel):
    """Schema for updating profile"""
    email: Optional[EmailStr] = None
    avatar_url: Optional[str] = Field(default=None, max_length=500)
