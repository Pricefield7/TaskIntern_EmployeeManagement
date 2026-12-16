from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import LeaveRequest, LeaveType


class LeaveRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_types(self, company_id: int):
        return list(self.db.scalars(select(LeaveType).where(
            LeaveType.company_id == company_id, LeaveType.is_active.is_(True)
        ).order_by(LeaveType.name.asc())))

    def get_type(self, company_id: int, leave_type_id: int):
        return self.db.scalar(select(LeaveType).where(
            LeaveType.id == leave_type_id,
            LeaveType.company_id == company_id,
            LeaveType.is_active.is_(True),
        ))

    def add(self, request: LeaveRequest):
        self.db.add(request)
        self.db.commit()
        self.db.refresh(request)
        return request

    def get_for_employee(self, company_id: int, employee_id: int, request_id: int):
        return self.db.scalar(select(LeaveRequest).where(
            LeaveRequest.id == request_id,
            LeaveRequest.company_id == company_id,
            LeaveRequest.employee_id == employee_id,
        ))

    def list_for_employee(self, company_id: int, employee_id: int):
        return list(self.db.scalars(select(LeaveRequest).where(
            LeaveRequest.company_id == company_id,
            LeaveRequest.employee_id == employee_id,
        ).order_by(LeaveRequest.created_at.desc())))

    def list_pending(self, company_id: int):
        return list(self.db.scalars(select(LeaveRequest).where(
            LeaveRequest.company_id == company_id,
            LeaveRequest.status == "pending",
        ).order_by(LeaveRequest.created_at.asc())))

    def get_pending(self, company_id: int, request_id: int):
        return self.db.scalar(select(LeaveRequest).where(
            LeaveRequest.id == request_id,
            LeaveRequest.company_id == company_id,
            LeaveRequest.status == "pending",
        ))

    def save(self, request: LeaveRequest):
        self.db.commit()
        self.db.refresh(request)
        return request
