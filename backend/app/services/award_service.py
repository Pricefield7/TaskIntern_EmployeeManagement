from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models import AwardIssuance, AwardRule, AwardTier, User
from app.repositories.award_repository import AwardRepository
from app.schemas import AwardIssueCreate, AwardRuleCreate, AwardTierCreate


class AwardService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = AwardRepository(db)

    def _company(self, user: User):
        if user.company_id is None:
            raise HTTPException(status_code=403, detail="A company workspace is required")
        return user.company_id

    def list_tiers(self, user: User):
        return self.repository.list_tiers(self._company(user))

    def create_tier(self, payload: AwardTierCreate, user: User):
        company_id = self._company(user)
        tier = AwardTier(company_id=company_id, **payload.model_dump())
        try:
            return self.repository.add_tier(tier)
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Award tier code already exists")

    def list_rules(self, user: User):
        return self.repository.list_rules(self._company(user))

    def create_rule(self, payload: AwardRuleCreate, user: User):
        company_id = self._company(user)
        rule = AwardRule(company_id=company_id, **payload.model_dump())
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def list_mine(self, user: User):
        return self.repository.list_for_employee(self._company(user), user.id)

    def issue(self, payload: AwardIssueCreate, user: User):
        company_id = self._company(user)
        employee = self.repository.get_employee(company_id, payload.employee_id)
        if employee is None:
            raise HTTPException(status_code=404, detail="Employee was not found in this workspace")
        rule = self.repository.get_rule(company_id, payload.rule_id)
        if rule is None:
            raise HTTPException(status_code=404, detail="Award rule was not found")
        if self.repository.issuance_exists(company_id, employee.id, rule.id, payload.period_key):
            raise HTTPException(status_code=409, detail="This award has already been issued for the selected period")
        issuance = AwardIssuance(
            company_id=company_id, employee_id=employee.id, rule_id=rule.id,
            period_key=payload.period_key, points=rule.points, reason=payload.reason.strip(),
            issued_by=user.id,
        )
        try:
            return self.repository.add_issuance(issuance)
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="This award has already been issued for the selected period")
