from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import User, WellnessEntry, WellnessGoal
from app.schemas import WellnessEntryCreate, WellnessEntryResponse, WellnessGoalCreate

router = APIRouter(prefix="/wellness", tags=["Wellness"])


@router.post("/entries", response_model=WellnessEntryResponse, status_code=status.HTTP_201_CREATED)
def add_wellness_entry(payload: WellnessEntryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    entry = WellnessEntry(
        company_id=user.company_id,
        employee_id=user.id,
        metric=payload.metric.lower(),
        value=payload.value,
        unit=payload.unit,
        source=payload.source,
        recorded_at=payload.recorded_at,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/entries/me", response_model=list[WellnessEntryResponse])
def my_wellness_entries(limit: int = 100, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    safe_limit = min(max(limit, 1), 250)
    statement = select(WellnessEntry).where(
        WellnessEntry.company_id == user.company_id,
        WellnessEntry.employee_id == user.id,
    ).order_by(WellnessEntry.recorded_at.desc()).limit(safe_limit)
    return list(db.scalars(statement))


@router.get("/goals")
def active_wellness_goals(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    statement = select(WellnessGoal).where(
        WellnessGoal.company_id == user.company_id,
        WellnessGoal.is_active.is_(True),
    )
    if user.role not in ("hr", "company_admin"):
        from sqlalchemy import or_
        visible_scopes = [WellnessGoal.scope == "company"]
        if user.department:
            visible_scopes.append(
                (WellnessGoal.scope == "department") & (WellnessGoal.department == user.department)
            )
        visible_scopes.append(
            (WellnessGoal.scope == "individual") & (WellnessGoal.employee_id == user.id)
        )
        statement = statement.where(or_(*visible_scopes))
    statement = statement.order_by(WellnessGoal.metric.asc())
    return list(db.scalars(statement))


@router.post("/goals", status_code=status.HTTP_201_CREATED)
def create_wellness_goal(payload: WellnessGoalCreate, db: Session = Depends(get_db), user: User = Depends(require_roles("hr", "company_admin"))):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    if payload.employee_id is not None:
        employee = db.scalar(select(User).where(User.id == payload.employee_id, User.company_id == user.company_id))
        if employee is None:
            raise HTTPException(status_code=404, detail="Employee was not found in this workspace")
    goal = WellnessGoal(company_id=user.company_id, **payload.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal
