from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import User
from app.schemas import (
    AwardIssueCreate, AwardIssuanceResponse, AwardRuleCreate, AwardRuleResponse,
    AwardTierCreate, AwardTierResponse,
)
from app.services.award_service import AwardService

router = APIRouter(prefix="/awards", tags=["Recognition"])


@router.get("/tiers", response_model=list[AwardTierResponse])
def list_tiers(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return AwardService(db).list_tiers(user)


@router.post("/tiers", response_model=AwardTierResponse, status_code=status.HTTP_201_CREATED)
def create_tier(payload: AwardTierCreate, db: Session = Depends(get_db), user: User = Depends(require_roles("hr", "company_admin"))):
    return AwardService(db).create_tier(payload, user)


@router.get("/rules", response_model=list[AwardRuleResponse])
def list_rules(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return AwardService(db).list_rules(user)


@router.post("/rules", response_model=AwardRuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(payload: AwardRuleCreate, db: Session = Depends(get_db), user: User = Depends(require_roles("hr", "company_admin"))):
    return AwardService(db).create_rule(payload, user)


@router.get("/me", response_model=list[AwardIssuanceResponse])
def my_awards(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return AwardService(db).list_mine(user)


@router.post("/issue", response_model=AwardIssuanceResponse, status_code=status.HTTP_201_CREATED)
def issue_award(payload: AwardIssueCreate, db: Session = Depends(get_db), user: User = Depends(require_roles("hr", "company_admin"))):
    return AwardService(db).issue(payload, user)
