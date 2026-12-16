from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Company, User


class CompanyRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_slug(self, slug: str):
        return self.db.scalar(select(Company).where(Company.slug == slug))

    def create(self, company: Company) -> Company:
        self.db.add(company)
        self.db.flush()
        return company

    def list_all(self, search: str | None = None):
        statement = select(Company).order_by(Company.created_at.desc())
        if search:
            statement = statement.where(Company.name.ilike(f"%{search.strip()}%"))
        return list(self.db.scalars(statement))

    def employee_counts(self):
        rows = self.db.execute(
            select(User.company_id, func.count(User.id))
            .where(User.company_id.is_not(None))
            .group_by(User.company_id)
        )
        return {company_id: count for company_id, count in rows}
