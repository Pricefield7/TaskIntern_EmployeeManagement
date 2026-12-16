from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import WellnessEntry, WellnessGoal, User
from app.schemas import WellnessEntryCreate, WellnessEntryResponse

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
    return list(db.scalars(select(WellnessEntry).where(
        WellnessEntry.company_id == user.company_id,
        WellnessEntry.employee_id == user.id,
    ).order_by(WellnessEntry.recorded_at.desc()).limit(safe_limit)))


@router.get("/goals")
def active_wellness_goals(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.company_id is None:
        raise HTTPException(status_code=403, detail="A company workspace is required")
    return list(db.scalars(select(WellnessGoal).where(
        WellnessGoal.company_id == user.company_id,
        WellnessGoal.is_active.is_(True),
    ).order_by(WellnessGoal.metric.asc())))


@router.post("/goals", status_code=status.HTTP_201_CREATED)
def create_wellness_goal(payload: dict, db: Session = Depends(get_db), user: User = Depends(require_roles("hr", "company_admin"))):
    required = {"metric", "target_value", "unit", "period", "scope", "starts_on"}
    if not required.issubset(payload):
        raise HTTPException(status_code=422, detail="Missing required goal fields")
    goal = WellnessGoal(company_id=user.company_id, **payload)
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal
