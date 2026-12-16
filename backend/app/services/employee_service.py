from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.models import User
from app.repositories.employee_repository import EmployeeRepository
from app.schemas import EmployeeCreate


class EmployeeService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EmployeeRepository(db)

    def list(self, user: User, search: str | None = None):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return self.repository.list_company(user.company_id, search, user.id if user.role == "manager" else None)

    def create(self, payload: EmployeeCreate, actor: User):
        if actor.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        email = str(payload.email).lower()
        if self.repository.email_exists(actor.company_id, email):
            raise HTTPException(status_code=409, detail="An account with this email already exists")
        manager_id = payload.manager_id
        if manager_id is not None and self.repository.get_manager(actor.company_id, manager_id) is None:
            raise HTTPException(status_code=422, detail="Selected manager is not active in this workspace")
        employee = User(
            company_id=actor.company_id,
            full_name=payload.full_name.strip(),
            email=email,
            password_hash=hash_password(payload.temporary_password),
            role=payload.role,
            department=payload.department.strip() if payload.department else None,
            designation=payload.designation.strip() if payload.designation else None,
            manager_id=manager_id,
            is_active=True,
        )
        try:
            self.db.add(employee)
            self.db.commit()
            self.db.refresh(employee)
            return employee
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="An account with this email already exists")
