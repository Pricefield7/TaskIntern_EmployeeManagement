from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.models import User
from app.schemas import LoginRequest, TokenResponse, UserSummary

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    matches = list(db.scalars(select(User).where(User.email == payload.email.lower(), User.is_active.is_(True))))
    if not matches:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email or password is incorrect")
    if len(matches) > 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This email belongs to more than one workspace. Workspace selection is required.")
    user = matches[0]
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email or password is incorrect")
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return TokenResponse(access_token=token, expires_in=20 * 60)


@router.get("/me", response_model=UserSummary)
def me(user: User = Depends(__import__("app.api.deps", fromlist=["get_current_user"]).get_current_user)):
    return user
