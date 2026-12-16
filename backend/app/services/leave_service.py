from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import LeaveRequest, User
from app.repositories.leave_repository import LeaveRepository
from app.schemas import LeaveCreate, LeaveDecision


class LeaveService:
    def __init__(self, db: Session):
        self.repository = LeaveRepository(db)

    def list_types(self, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return self.repository.list_types(user.company_id)

    def create(self, payload: LeaveCreate, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        leave_type = self.repository.get_type(user.company_id, payload.leave_type_id)
        if leave_type is None:
            raise HTTPException(status_code=404, detail="Leave type was not found")
        request = LeaveRequest(
            company_id=user.company_id, employee_id=user.id,
            leave_type_id=leave_type.id, start_date=payload.start_date,
            end_date=payload.end_date, reason=payload.reason.strip(), status="pending",
        )
        return self.repository.add(request)

    def list_mine(self, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return self.repository.list_for_employee(user.company_id, user.id)

    def cancel(self, request_id: int, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        request = self.repository.get_for_employee(user.company_id, user.id, request_id)
        if request is None:
            raise HTTPException(status_code=404, detail="Leave request was not found")
        if request.status != "pending":
            raise HTTPException(status_code=409, detail="Only pending requests can be cancelled")
        request.status = "cancelled"
        return self.repository.save(request)

    def list_pending(self, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return self.repository.list_pending(user.company_id)

    def decide(self, request_id: int, payload: LeaveDecision, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        request = self.repository.get_pending(user.company_id, request_id)
        if request is None:
            raise HTTPException(status_code=404, detail="Pending leave request was not found")
        if request.employee_id == user.id:
            raise HTTPException(status_code=403, detail="You cannot approve your own leave request")
        request.status = payload.status
        request.decided_by = user.id
        request.decision_note = payload.decision_note
        request.decided_at = datetime.now(timezone.utc)
        return self.repository.save(request)
