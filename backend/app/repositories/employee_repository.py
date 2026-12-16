from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import User


class EmployeeRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_company(self, company_id: int, search: str | None = None, manager_id: int | None = None):
        statement = select(User).where(User.company_id == company_id).order_by(User.full_name.asc())
        if manager_id is not None:
            statement = statement.where(User.manager_id == manager_id)
        if search:
            term = f"%{search.strip()}%"
            statement = statement.where(User.full_name.ilike(term) | User.email.ilike(term))
        return list(self.db.scalars(statement))

    def get_manager(self, company_id: int, manager_id: int):
        return self.db.scalar(select(User).where(
            User.id == manager_id, User.company_id == company_id,
            User.role == "manager", User.is_active.is_(True),
        ))

    def email_exists(self, company_id: int, email: str) -> bool:
        return self.db.scalar(select(User.id).where(User.company_id == company_id, User.email == email)) is not None
