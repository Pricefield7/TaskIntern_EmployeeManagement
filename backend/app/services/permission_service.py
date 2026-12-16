from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import PermissionRequest, User
from app.repositories.permission_repository import PermissionRepository
from app.schemas import PermissionCreate, PermissionDecision


class PermissionService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = PermissionRepository(db)

    def create(self, payload: PermissionCreate, user: User) -> PermissionRequest:
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        if payload.request_date < datetime.now(timezone.utc).date():
            raise HTTPException(status_code=422, detail="Permission date cannot be in the past")
        if bool(payload.start_time) != bool(payload.end_time):
            raise HTTPException(status_code=422, detail="Both start and end time are required")
        if payload.start_time and payload.end_time and payload.end_time <= payload.start_time:
            raise HTTPException(status_code=422, detail="End time must be later than start time")
        request = PermissionRequest(
            company_id=user.company_id,
            employee_id=user.id,
            request_type=payload.request_type,
            request_date=payload.request_date,
            start_time=payload.start_time,
            end_time=payload.end_time,
            reason=payload.reason.strip(),
            status="pending",
        )
        try:
            self.repository.create(request)
            self.db.commit()
            self.db.refresh(request)
            return request
        except Exception:
            self.db.rollback()
            raise

    def list_mine(self, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return self.repository.list_for_employee(user.company_id, user.id)

    def list_pending(self, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return self.repository.get_pending(user.company_id, user.id if user.role == "manager" else None)

    def decide(self, request_id: int, payload: PermissionDecision, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        request = self.repository.get_pending_by_id(request_id, user.company_id, user.id if user.role == "manager" else None)
        if request is None:
            raise HTTPException(status_code=404, detail="Pending permission request was not found")
        if request.employee_id == user.id:
            raise HTTPException(status_code=403, detail="You cannot approve your own request")
        request.status = payload.status
        request.decided_by = user.id
        request.decision_note = payload.decision_note
        request.decided_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(request)
        return request
