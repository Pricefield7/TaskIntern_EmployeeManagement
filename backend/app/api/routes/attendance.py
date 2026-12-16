from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import AttendanceRecord, User
from app.schemas import AttendanceResponse

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/check-in", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def check_in(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    now = datetime.now(timezone.utc)
    record = db.scalar(select(AttendanceRecord).where(
        AttendanceRecord.company_id == user.company_id,
        AttendanceRecord.employee_id == user.id,
        AttendanceRecord.work_date == now.date(),
    ))
    if record is not None:
        raise HTTPException(status_code=409, detail="Attendance has already been started for today")
    record = AttendanceRecord(
        company_id=user.company_id,
        employee_id=user.id,
        work_date=now.date(),
        check_in_at=now,
        status="present",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.post("/check-out", response_model=AttendanceResponse)
def check_out(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    now = datetime.now(timezone.utc)
    record = db.scalar(select(AttendanceRecord).where(
        AttendanceRecord.company_id == user.company_id,
        AttendanceRecord.employee_id == user.id,
        AttendanceRecord.work_date == now.date(),
    ))
    if record is None or record.check_out_at is not None:
        raise HTTPException(status_code=409, detail="There is no active attendance session to check out")
    record.check_out_at = now
    record.working_minutes = max(0, int((now - record.check_in_at).total_seconds() // 60))
    db.commit()
    db.refresh(record)
    return record


@router.get("/me", response_model=list[AttendanceResponse])
def my_attendance(limit: int = 30, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    safe_limit = min(max(limit, 1), 100)
    return list(db.scalars(
        select(AttendanceRecord)
        .where(AttendanceRecord.company_id == user.company_id, AttendanceRecord.employee_id == user.id)
        .order_by(AttendanceRecord.work_date.desc())
        .limit(safe_limit)
    ))
