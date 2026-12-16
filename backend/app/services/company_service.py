from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Company, LeaveType, User
from app.repositories.company_repository import CompanyRepository
from app.schemas import CompanyCreate, CompanyStatusUpdate


class CompanyService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = CompanyRepository(db)

    def create(self, payload: CompanyCreate):
        slug = payload.slug.strip().lower()
        if self.repository.get_by_slug(slug):
            raise HTTPException(status_code=409, detail="Workspace slug is already in use")
        company = Company(name=payload.name.strip(), slug=slug, plan_code=payload.plan_code.lower(), status="active")
        try:
            self.repository.create(company)
            admin = User(
                company_id=company.id,
                full_name=payload.admin_name.strip(),
                email=str(payload.admin_email).lower(),
                password_hash=hash_password(payload.admin_password),
                role="company_admin",
                is_active=True,
            )
            self.db.add(admin)
            self.db.add_all([
                LeaveType(company_id=company.id, name='Annual leave', annual_allowance=12, is_paid=True),
                LeaveType(company_id=company.id, name='Sick leave', annual_allowance=10, is_paid=True),
                LeaveType(company_id=company.id, name='Personal leave', annual_allowance=3, is_paid=True),
            ])
            self.db.commit()
            self.db.refresh(company)
            return company
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Company or administrator already exists")
        except Exception:
            self.db.rollback()
            raise

    def list_all(self, search: str | None = None):
        companies = self.repository.list_all(search)
        counts = self.repository.employee_counts()
        return [
            {
                "id": company.id,
                "name": company.name,
                "slug": company.slug,
                "status": company.status,
                "plan_code": company.plan_code,
                "employee_count": counts.get(company.id, 0),
                "created_at": company.created_at,
            }
            for company in companies
        ]

    def update_status(self, company_id: int, payload: CompanyStatusUpdate):
        company = self.db.get(Company, company_id)
        if company is None:
            raise HTTPException(status_code=404, detail="Company was not found")
        company.status = payload.status
        self.db.commit()
        self.db.refresh(company)
        return company
