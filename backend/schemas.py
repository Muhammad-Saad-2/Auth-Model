"""
Pydantic models for request/response validation with strict regex patterns
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re


class UserRegistration(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., max_length=254)
    password: str = Field(..., min_length=8, max_length=128)
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        # Strict email regex pattern
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower()
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        # Password must have: min 8 chars, 1 uppercase, 1 lowercase, 1 number
        password_pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$'
        if not re.match(password_pattern, v):
            raise ValueError(
                'Password must be at least 8 characters long and contain '
                'at least one uppercase letter, one lowercase letter, and one number'
            )
        return v
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        # Username can only contain alphanumeric characters and underscores
        username_pattern = r'^[a-zA-Z0-9_]+$'
        if not re.match(username_pattern, v):
            raise ValueError('Username can only contain letters, numbers, and underscores')
        return v


class UserLogin(BaseModel):
    email: str = Field(..., max_length=254)
    password: str = Field(..., min_length=1)
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower()


class OTPVerification(BaseModel):
    email: str = Field(..., max_length=254)
    otp: str = Field(..., min_length=6, max_length=6)
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower()
    
    @field_validator('otp')
    @classmethod
    def validate_otp(cls, v):
        if not v.isdigit():
            raise ValueError('OTP must contain only digits')
        return v


class OTPResend(BaseModel):
    email: str = Field(..., max_length=254)
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower()


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_verified: bool


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None


class Message(BaseModel):
    message: str