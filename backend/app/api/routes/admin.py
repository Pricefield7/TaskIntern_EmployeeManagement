from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.models import User
from app.schemas import CompanyCreate, CompanyResponse, CompanyStatusUpdate
from app.services.company_service import CompanyService

router = APIRouter(prefix="/admin/companies", tags=["Platform administration"])


@router.get("")
def list_companies(
    search: str | None = Query(default=None, max_length=120),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("super_admin")),
):
    return CompanyService(db).list_all(search)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("super_admin")),
):
    return CompanyService(db).create(payload)


@router.patch("/{company_id}/status", response_model=CompanyResponse)
def update_company_status(
    company_id: int,
    payload: CompanyStatusUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("super_admin")),
):
    return CompanyService(db).update_status(company_id, payload)
