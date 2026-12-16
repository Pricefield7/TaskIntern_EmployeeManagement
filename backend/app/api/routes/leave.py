from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import User
from app.schemas import LeaveCreate, LeaveDecision, LeaveResponse, LeaveTypeResponse
from app.services.leave_service import LeaveService

router = APIRouter(tags=["Leave management"])


@router.get("/leave-types", response_model=list[LeaveTypeResponse])
def list_leave_types(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return LeaveService(db).list_types(user)


@router.post("/leave-requests", response_model=LeaveResponse, status_code=status.HTTP_201_CREATED)
def create_leave_request(payload: LeaveCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return LeaveService(db).create(payload, user)


@router.get("/leave-requests/me", response_model=list[LeaveResponse])
def my_leave_requests(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return LeaveService(db).list_mine(user)


@router.post("/leave-requests/{request_id}/cancel", response_model=LeaveResponse)
def cancel_leave_request(request_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return LeaveService(db).cancel(request_id, user)


@router.get("/leave-requests", response_model=list[LeaveResponse])
def company_leave_queue(db: Session = Depends(get_db), user: User = Depends(require_roles("manager", "hr", "company_admin"))):
    return LeaveService(db).list_pending(user)


@router.post("/leave-requests/{request_id}/decision", response_model=LeaveResponse)
def decide_leave_request(request_id: int, payload: LeaveDecision, db: Session = Depends(get_db), user: User = Depends(require_roles("manager", "hr", "company_admin"))):
    return LeaveService(db).decide(request_id, payload, user)
