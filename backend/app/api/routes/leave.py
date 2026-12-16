from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import LeaveRequest, LeaveType, User
from app.schemas import LeaveCreate, LeaveDecision, LeaveResponse

router = APIRouter(prefix="/leave-requests", tags=["Leave management"])


@router.post("", response_model=LeaveResponse, status_code=status.HTTP_201_CREATED)
def create_leave_request(payload: LeaveCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    leave_type = db.scalar(select(LeaveType).where(
        LeaveType.id == payload.leave_type_id,
        LeaveType.company_id == user.company_id,
        LeaveType.is_active.is_(True),
    ))
    if leave_type is None:
        raise HTTPException(status_code=404, detail="Leave type was not found")
    request = LeaveRequest(
        company_id=user.company_id,
        employee_id=user.id,
        leave_type_id=leave_type.id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        reason=payload.reason,
        status="pending",
    )
    db.add(request)
    db.commit()
    db.refresh(request)
    return request


@router.get("/me", response_model=list[LeaveResponse])
def my_leave_requests(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    return list(db.scalars(select(LeaveRequest).where(
        LeaveRequest.company_id == user.company_id,
        LeaveRequest.employee_id == user.id,
    ).order_by(LeaveRequest.created_at.desc())))


@router.post("/{request_id}/cancel", response_model=LeaveResponse)
def cancel_leave_request(request_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    request = db.scalar(select(LeaveRequest).where(
        LeaveRequest.id == request_id,
        LeaveRequest.company_id == user.company_id,
        LeaveRequest.employee_id == user.id,
    ))
    if request is None:
        raise HTTPException(status_code=404, detail="Leave request was not found")
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="Only pending requests can be cancelled")
    request.status = "cancelled"
    db.commit()
    db.refresh(request)
    return request


@router.get("", response_model=list[LeaveResponse])
def company_leave_queue(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("manager", "hr", "company_admin")),
):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    return list(db.scalars(select(LeaveRequest).where(
        LeaveRequest.company_id == user.company_id,
        LeaveRequest.status == "pending",
    ).order_by(LeaveRequest.created_at.asc())))


@router.post("/{request_id}/decision", response_model=LeaveResponse)
def decide_leave_request(
    request_id: int,
    payload: LeaveDecision,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("manager", "hr", "company_admin")),
):
    request = db.scalar(select(LeaveRequest).where(
        LeaveRequest.id == request_id,
        LeaveRequest.company_id == user.company_id,
        LeaveRequest.status == "pending",
    ))
    if request is None:
        raise HTTPException(status_code=404, detail="Pending leave request was not found")
    request.status = payload.status
    request.decided_by = user.id
    request.decision_note = payload.decision_note
    request.decided_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(request)
    return request
