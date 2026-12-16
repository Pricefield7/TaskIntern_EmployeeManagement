from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import AttendanceRecord, User
from app.schemas import AttendanceResponse, AttendanceTeamResponse

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/check-in", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def check_in(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    now = datetime.now(timezone.utc)
    record = db.scalar(select(AttendanceRecord).where(
        AttendanceRecord.company_id == user.company_id,
        AttendanceRecord.employee_id == user.id,
        or_(AttendanceRecord.work_date == now.date(), AttendanceRecord.check_out_at.is_(None)),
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
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Attendance has already been started for today")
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
        AttendanceRecord.check_out_at.is_(None),
    ).order_by(AttendanceRecord.work_date.desc()))
    if record is None:
        raise HTTPException(status_code=409, detail="There is no active attendance session to check out")
    record.check_out_at = now
    check_in_at = record.check_in_at
    if check_in_at.tzinfo is None:
        check_in_at = check_in_at.replace(tzinfo=timezone.utc)
    record.working_minutes = max(0, int((now - check_in_at).total_seconds() // 60))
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


@router.get("", response_model=list[AttendanceTeamResponse])
def company_attendance(
    work_date: date | None = None,
    department: str | None = Query(default=None, max_length=100),
    attendance_status: str | None = Query(default=None, alias="status", pattern="^(present|absent|late|half_day)$"),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("manager", "hr", "company_admin")),
):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    statement = select(AttendanceRecord, User).join(
        User, User.id == AttendanceRecord.employee_id
    ).where(AttendanceRecord.company_id == user.company_id)
    if user.role == "manager":
        statement = statement.where(User.manager_id == user.id)
    if work_date is not None:
        statement = statement.where(AttendanceRecord.work_date == work_date)
    if department:
        statement = statement.where(User.department == department)
    if attendance_status:
        statement = statement.where(AttendanceRecord.status == attendance_status)
    rows = db.execute(statement.order_by(AttendanceRecord.work_date.desc(), AttendanceRecord.check_in_at.desc()).limit(limit))
    return [
        {
            "id": record.id,
            "employee_id": employee.id,
            "employee_name": employee.full_name,
            "department": employee.department,
            "work_date": record.work_date,
            "check_in_at": record.check_in_at,
            "check_out_at": record.check_out_at,
            "working_minutes": record.working_minutes,
            "status": record.status,
        }
        for record, employee in rows
    ]
