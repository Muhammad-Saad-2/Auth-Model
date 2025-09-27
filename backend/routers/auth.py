"""
Main authentication router with endpoints for register, login, OTP verification, etc.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from backend.database import get_session, get_user_by_email, create_user, verify_user
from backend.schemas import (
    UserRegistration, OTPVerification, OTPResend, Token, Message, UserResponse
)
from backend.auth_utils import (
    get_password_hash, authenticate_user, create_access_token, create_refresh_token
)
from backend.services.redis_service import redis_service
from backend.services.email_service import email_service


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=Message)
async def register_user(
    user_data: UserRegistration,
    session: Session = Depends(get_session)
):
    """Register a new user and send OTP for email verification"""
    
    # Check if user already exists by email
    existing_user = get_user_by_email(session, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )
    
    # Check if username is taken
    from backend.database import get_user_by_username
    existing_username = get_user_by_username(session, user_data.username)
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken"
        )
    
    # Hash password and create user
    hashed_password = get_password_hash(user_data.password)
    user = create_user(session, user_data.username, user_data.email, hashed_password)
    
    # Generate and store OTP
    otp = redis_service.generate_otp()
    if not redis_service.store_otp(user_data.email, otp):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate OTP. Please try again."
        )
    
    # Send OTP email
    email_sent = await email_service.send_otp_email(user_data.email, user_data.username, otp)
    if not email_sent:
        # Clean up if email fails
        redis_service.delete_otp(user_data.email)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email. Please try again."
        )
    
    return Message(message="Registration successful. Please check your email for the OTP verification code.")


@router.post("/resend-otp", response_model=Message)
async def resend_otp(
    otp_data: OTPResend,
    session: Session = Depends(get_session)
):
    """Resend OTP for email verification"""
    
    # Check if user exists
    user = get_user_by_email(session, otp_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user is already verified
    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    # Generate new OTP and overwrite existing one
    otp = redis_service.generate_otp()
    if not redis_service.store_otp(otp_data.email, otp):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate OTP. Please try again."
        )
    
    # Send OTP email
    email_sent = await email_service.send_otp_email(otp_data.email, user.username, otp)
    if not email_sent:
        redis_service.delete_otp(otp_data.email)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email. Please try again."
        )
    
    return Message(message="OTP has been resent to your email address.")


@router.post("/verify-otp", response_model=Token)
async def verify_otp(
    otp_data: OTPVerification,
    session: Session = Depends(get_session)
):
    """Verify OTP and complete email verification"""
    
    # Check if user exists
    user = get_user_by_email(session, otp_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user is already verified
    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    # Verify OTP
    stored_otp = redis_service.get_otp(otp_data.email)
    if not stored_otp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="OTP has expired or does not exist. Please request a new one."
        )
    
    if stored_otp != otp_data.otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP"
        )
    
    # Mark user as verified
    if not verify_user(session, otp_data.email):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify user. Please try again."
        )
    
    # Delete OTP from Redis
    redis_service.delete_otp(otp_data.email)
    
    # Send welcome email
    await email_service.send_welcome_email(otp_data.email, user.username)
    
    # Generate tokens
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )


@router.post("/token", response_model=Token)
async def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    """User login with OAuth2 password flow"""
    
    # Authenticate user
    user = authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is verified
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email address before logging in. Check your email for the OTP."
        )
    
    # Generate tokens
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )