from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import User
from app.schemas import EmployeeCreate, EmployeeResponse
from app.services.employee_service import EmployeeService

router = APIRouter(prefix="/employees", tags=["People"])


@router.get("", response_model=list[EmployeeResponse])
def list_employees(
    search: str | None = Query(default=None, max_length=120),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("manager", "hr", "company_admin")),
):
    return EmployeeService(db).list(user, search)


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(
    payload: EmployeeCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("hr", "company_admin")),
):
    return EmployeeService(db).create(payload, user)
