from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import User
from app.schemas import PermissionCreate, PermissionDecision, PermissionResponse
from app.services.permission_service import PermissionService

router = APIRouter(prefix="/permissions", tags=["Permissions"])


@router.post("", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
def create_permission(payload: PermissionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return PermissionService(db).create(payload, user)


@router.get("/me", response_model=list[PermissionResponse])
def my_permissions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return PermissionService(db).list_mine(user)


@router.get("", response_model=list[PermissionResponse])
def pending_permissions(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("manager", "hr", "company_admin")),
):
    return PermissionService(db).list_pending(user)


@router.post("/{request_id}/decision", response_model=PermissionResponse)
def decide_permission(
    request_id: int,
    payload: PermissionDecision,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("manager", "hr", "company_admin")),
):
    return PermissionService(db).decide(request_id, payload, user)
