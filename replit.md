# FastAPI Authentication System

## Overview

This is a production-ready, full-stack user authentication system built with FastAPI and Streamlit. The backend follows a microservice-ready, highly modular architecture with comprehensive security features including JWT token authentication, email verification via OTP, password hashing, and Redis-based session management. The system includes a complete Streamlit frontend for user interaction and is designed to be highly secure, error-resilient, and production-ready.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
The backend follows a clean, modular FastAPI architecture with clear separation of concerns:

- **Entry Point**: `main.py` serves as a minimal entry point that only imports and includes routers, with no business logic
- **Routing Layer**: Separate routers for authentication (`/auth`) and user management (`/users`) endpoints
- **Service Layer**: Dedicated services for email delivery (`email_service.py`) and Redis operations (`redis_service.py`)
- **Data Layer**: SQLModel-based database interactions with PostgreSQL
- **Authentication Layer**: JWT token management with OAuth2 password bearer scheme

### Database Design
- **ORM**: SQLModel (built on SQLAlchemy) for type-safe database operations
- **User Model**: Minimal user table with username, email, hashed password, and verification status
- **Connection Management**: Automatic connection pooling and session handling

### Security Architecture
- **Password Security**: Argon2 hashing algorithm for password storage
- **Token Authentication**: JWT access and refresh token system with configurable expiration
- **Email Verification**: OTP-based email verification using Redis for temporary storage
- **Input Validation**: Strict regex patterns for email, password, and username validation

### Frontend Architecture
- **Framework**: Streamlit for rapid prototyping and user interface
- **State Management**: Session-based state management for user authentication flow
- **API Integration**: Direct HTTP requests to FastAPI backend endpoints

### Configuration Management
- **Environment Variables**: Pydantic Settings for type-safe configuration management
- **Flexible Deployment**: Support for development and production environments through `.env` files

## External Dependencies

### Core Framework Dependencies
- **FastAPI**: Modern, fast web framework for building APIs
- **SQLModel**: Type-safe ORM built on SQLAlchemy and Pydantic
- **Streamlit**: Frontend framework for rapid web app development

### Database & Caching
- **PostgreSQL**: Primary relational database (via `psycopg2-binary`)
- **Redis**: In-memory data store for OTP storage and session management

### Authentication & Security
- **python-jose**: JWT token creation and verification
- **passlib**: Password hashing with Argon2 support
- **bcrypt**: Additional cryptographic support
- **cryptography**: Low-level cryptographic primitives

### Email Services
- **fastapi-mail**: Email sending capabilities for OTP verification
- **aiosmtplib**: Async SMTP client for email delivery

### Validation & Serialization
- **Pydantic**: Data validation and serialization
- **email-validator**: Email format validation

### Configuration & Environment
- **python-dotenv**: Environment variable management
- **pydantic-settings**: Type-safe settings management

### Development & Utilities
- **requests**: HTTP client for frontend-backend communication
- **python-multipart**: Form data handling for OAuth2 authentication
- **GitPython**: Git integration capabilities

The system is designed to gracefully handle missing external services (Redis, email) by logging warnings and continuing operation with reduced functionality, making it suitable for both development and production environments.