"""
SQLModel setup, User model, and session handling
"""
from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import Optional
from backend.config import settings


class User(SQLModel, table=True):
    """User model for PostgreSQL database"""
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True, max_length=50)
    email: str = Field(unique=True, index=True, max_length=254)
    hashed_password: str = Field(max_length=255)
    is_verified: bool = Field(default=False)


# Database engine
engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
    pool_recycle=300
)


def create_db_and_tables():
    """Create database tables"""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Database session dependency"""
    with Session(engine) as session:
        yield session


def get_user_by_email(session: Session, email: str) -> Optional[User]:
    """Get user by email"""
    statement = select(User).where(User.email == email)
    return session.exec(statement).first()


def get_user_by_username(session: Session, username: str) -> Optional[User]:
    """Get user by username"""
    statement = select(User).where(User.username == username)
    return session.exec(statement).first()


def create_user(session: Session, username: str, email: str, hashed_password: str) -> User:
    """Create a new user"""
    user = User(username=username, email=email, hashed_password=hashed_password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def verify_user(session: Session, email: str) -> bool:
    """Mark user as verified"""
    user = get_user_by_email(session, email)
    if user:
        user.is_verified = True
        session.add(user)
        session.commit()
        return True
    return False