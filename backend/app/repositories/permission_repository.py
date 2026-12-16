from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PermissionRequest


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

    def get_pending(self, company_id: int):
        return list(self.db.scalars(select(PermissionRequest).where(
            PermissionRequest.company_id == company_id,
            PermissionRequest.status == "pending",
        ).order_by(PermissionRequest.created_at.asc())))

    def get_pending_by_id(self, request_id: int, company_id: int):
        return self.db.scalar(select(PermissionRequest).where(
            PermissionRequest.id == request_id,
            PermissionRequest.company_id == company_id,
            PermissionRequest.status == "pending",
        ))

    def list_for_employee(self, company_id: int, employee_id: int):
        return list(self.db.scalars(select(PermissionRequest).where(
            PermissionRequest.company_id == company_id,
            PermissionRequest.employee_id == employee_id,
        ).order_by(PermissionRequest.created_at.desc())))
