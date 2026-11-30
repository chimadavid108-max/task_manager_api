from sqlalchemy import Column
from sqlalchemy.orm import Session
from config import SESSION_MINUTES
from exceptions import EmailTakenError, InvalidCredentials
from models import User
from schemas import RegisterUser, UserLogin
from security import hash_password, verify_password
from tokens import create_access_token, decode_access_token


def register_user(db: Session, data: RegisterUser) -> User:
    duplicted = db.query(User).filter_by(email=data.email).first()
    if duplicted is not None:
        raise EmailTakenError(data.email)

    email = data.email
    hashed_password = hash_password(data.password)
    user = User(email=email, hashed_password=hashed_password)

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login(db: Session, data: UserLogin) -> dict[str, str]:
    user = db.query(User).filter_by(email=data.email).first()
    if user is None:
        raise InvalidCredentials("Invalid credentials")

    verified = verify_password(password=data.password, hashed=user.hashed_password)
    if not verified:
        raise InvalidCredentials("Invalid credentials")

    token = create_access_token(user_id=user.id, expires_minutes=SESSION_MINUTES)
    return {"access_token": token, "token_type": "bearer"}


def get_access(db: Session, token: str) -> dict[str, Column[str] | Column[int]]:
    access_id = decode_access_token(token)
    user = db.query(User).filter_by(id=access_id).first()
    if user is None:
        raise InvalidCredentials("Not authenticated")
    return {"id": user.id, "email": user.email}
