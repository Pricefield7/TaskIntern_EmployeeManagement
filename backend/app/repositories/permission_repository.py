from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PermissionRequest, User


class PermissionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, request: PermissionRequest) -> PermissionRequest:
        self.db.add(request)
        self.db.flush()
        return request

    def get_for_employee(self, request_id: int, company_id: int, employee_id: int):
        return self.db.scalar(select(PermissionRequest).where(
            PermissionRequest.id == request_id,
            PermissionRequest.company_id == company_id,
            PermissionRequest.employee_id == employee_id,
        ))

    def get_pending(self, company_id: int, manager_id: int | None = None):
        statement = select(PermissionRequest).where(
            PermissionRequest.company_id == company_id,
            PermissionRequest.status == "pending",
        )
        if manager_id is not None:
            statement = statement.where(PermissionRequest.employee_id.in_(
                select(User.id).where(User.manager_id == manager_id)
            ))
        return list(self.db.scalars(statement.order_by(PermissionRequest.created_at.asc())))

    def get_pending_by_id(self, request_id: int, company_id: int, manager_id: int | None = None):
        statement = select(PermissionRequest).where(
            PermissionRequest.id == request_id,
            PermissionRequest.company_id == company_id,
            PermissionRequest.status == "pending",
        )
        if manager_id is not None:
            statement = statement.where(PermissionRequest.employee_id.in_(
                select(User.id).where(User.manager_id == manager_id)
            ))
        return self.db.scalar(statement)

    def list_for_employee(self, company_id: int, employee_id: int):
        return list(self.db.scalars(select(PermissionRequest).where(
            PermissionRequest.company_id == company_id,
            PermissionRequest.employee_id == employee_id,
        ).order_by(PermissionRequest.created_at.desc())))
