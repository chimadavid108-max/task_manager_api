from typing import Annotated
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import account
from exceptions import InvalidCredentials
from database import get_db
from models import User
from schemas import RegisterUser, UserLogin, UserOut
from tokens import decode_access_token

router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBearer()


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Session = Depends(get_db),
):
    access_id = decode_access_token(credentials.credentials)
    user = db.query(User).filter_by(id=access_id).first()
    if user is None:
        raise InvalidCredentials("Not authenticated")
    return user


@router.post("/register", status_code=201, response_model=UserOut)
def register_account(data: RegisterUser, db: Session = Depends(get_db)):
    return account.register_user(data=data, db=db)


@router.post("/login", status_code=200)
def login_account(data: UserLogin, db: Session = Depends(get_db)):
    return account.login(data=data, db=db)


@router.get("/me")
def get_access(
    creadentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Session = Depends(get_db),
):
    return account.get_access(token=creadentials.credentials, db=db)
