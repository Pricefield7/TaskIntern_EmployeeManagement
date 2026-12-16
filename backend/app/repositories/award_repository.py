from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import AwardIssuance, AwardRule, AwardTier, User


class AwardRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_tiers(self, company_id: int):
        return list(self.db.scalars(select(AwardTier).where(
            AwardTier.company_id == company_id, AwardTier.is_active.is_(True)
        ).order_by(AwardTier.points_required.asc())))

    def add_tier(self, tier: AwardTier):
        self.db.add(tier)
        self.db.commit()
        self.db.refresh(tier)
        return tier

    def list_rules(self, company_id: int):
        return list(self.db.scalars(select(AwardRule).where(
            AwardRule.company_id == company_id, AwardRule.is_active.is_(True)
        ).order_by(AwardRule.name.asc())))

    def add_rule(self, rule: AwardRule):
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def add_rule(self, rule: AwardRule):
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def get_rule(self, company_id: int, rule_id: int):
        return self.db.scalar(select(AwardRule).where(
            AwardRule.id == rule_id, AwardRule.company_id == company_id,
            AwardRule.is_active.is_(True)
        ))

    def get_employee(self, company_id: int, employee_id: int):
        return self.db.scalar(select(User).where(User.id == employee_id, User.company_id == company_id, User.is_active.is_(True)))

    def issuance_exists(self, company_id: int, employee_id: int, rule_id: int, period_key: str):
        return self.db.scalar(select(AwardIssuance.id).where(
            AwardIssuance.company_id == company_id, AwardIssuance.employee_id == employee_id,
            AwardIssuance.rule_id == rule_id, AwardIssuance.period_key == period_key
        )) is not None

    def add_issuance(self, issuance: AwardIssuance):
        self.db.add(issuance)
        self.db.commit()
        self.db.refresh(issuance)
        return issuance

    def list_for_employee(self, company_id: int, employee_id: int):
        return list(self.db.scalars(select(AwardIssuance).where(
            AwardIssuance.company_id == company_id, AwardIssuance.employee_id == employee_id
        ).order_by(AwardIssuance.created_at.desc())))
