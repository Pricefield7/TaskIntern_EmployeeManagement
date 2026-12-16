from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import LeaveRequest, LeaveType, User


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

    def has_overlapping_request(self, company_id: int, employee_id: int, start_date, end_date) -> bool:
        existing = self.db.scalar(select(LeaveRequest.id).where(
            LeaveRequest.company_id == company_id,
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.status.in_(["pending", "approved"]),
            LeaveRequest.start_date <= end_date,
            LeaveRequest.end_date >= start_date,
        ).limit(1))
        return existing is not None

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

    def list_pending(self, company_id: int, manager_id: int | None = None):
        statement = select(LeaveRequest).where(
            LeaveRequest.company_id == company_id,
            LeaveRequest.status == "pending",
        )
        if manager_id is not None:
            statement = statement.where(LeaveRequest.employee_id.in_(
                select(User.id).where(User.manager_id == manager_id)
            ))
        return list(self.db.scalars(statement.order_by(LeaveRequest.created_at.asc())))

    def get_pending(self, company_id: int, request_id: int, manager_id: int | None = None):
        statement = select(LeaveRequest).where(
            LeaveRequest.id == request_id,
            LeaveRequest.company_id == company_id,
            LeaveRequest.status == "pending",
        )
        if manager_id is not None:
            statement = statement.where(LeaveRequest.employee_id.in_(
                select(User.id).where(User.manager_id == manager_id)
            ))
        return self.db.scalar(statement)

    def save(self, request: LeaveRequest):
        self.db.commit()
        self.db.refresh(request)
        return request
