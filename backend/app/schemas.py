from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserSummary(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    company_id: int | None
    model_config = ConfigDict(from_attributes=True)


class AttendanceResponse(BaseModel):
    id: int
    work_date: date
    check_in_at: datetime
    check_out_at: datetime | None
    working_minutes: int | None
    status: str
    model_config = ConfigDict(from_attributes=True)


class LeaveCreate(BaseModel):
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str = Field(min_length=3, max_length=2000)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date")
        return self


class LeaveResponse(BaseModel):
    id: int
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class LeaveDecision(BaseModel):
    status: Literal["approved", "rejected"]
    decision_note: str | None = Field(default=None, max_length=1000)


class WellnessEntryCreate(BaseModel):
    metric: str = Field(min_length=2, max_length=40)
    value: Decimal = Field(gt=0)
    unit: str = Field(min_length=1, max_length=30)
    source: Literal["manual", "integration"] = "manual"
    recorded_at: datetime


class WellnessEntryResponse(BaseModel):
    id: int
    metric: str
    value: Decimal
    unit: str
    source: str
    recorded_at: datetime
    model_config = ConfigDict(from_attributes=True)


class WellnessGoalCreate(BaseModel):
    metric: str = Field(min_length=2, max_length=40)
    target_value: Decimal = Field(gt=0)
    unit: str = Field(min_length=1, max_length=30)
    period: Literal["daily", "weekly", "monthly"]
    scope: Literal["company", "department", "individual"] = "company"
    department: str | None = Field(default=None, max_length=100)
    employee_id: int | None = None
    starts_on: date
    ends_on: date | None = None

    @model_validator(mode="after")
    def validate_scope(self):
        if self.ends_on and self.ends_on < self.starts_on:
            raise ValueError("Goal end date must be on or after its start date")
        if self.scope == "department" and not self.department:
            raise ValueError("Department is required for a department goal")
        if self.scope == "individual" and self.employee_id is None:
            raise ValueError("Employee is required for an individual goal")
        if self.scope != "department" and self.department is not None:
            raise ValueError("Department can only be set for a department goal")
        if self.scope != "individual" and self.employee_id is not None:
            raise ValueError("Employee can only be set for an individual goal")
        return self


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    plan_code: str = Field(default="starter", min_length=2, max_length=40)
    admin_name: str = Field(min_length=2, max_length=160)
    admin_email: EmailStr
    admin_password: str = Field(min_length=12, max_length=128)


class CompanyStatusUpdate(BaseModel):
    status: Literal["active", "suspended", "deactivated"]


class CompanyResponse(BaseModel):
    id: int
    name: str
    slug: str
    status: str
    plan_code: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class PermissionCreate(BaseModel):
    request_type: Literal["late_arrival", "early_departure", "short_absence"]
    request_date: date
    start_time: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    end_time: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    reason: str = Field(min_length=3, max_length=2000)


class PermissionDecision(BaseModel):
    status: Literal["approved", "rejected"]
    decision_note: str | None = Field(default=None, max_length=1000)


class PermissionResponse(BaseModel):
    id: int
    request_type: str
    request_date: date
    start_time: str | None
    end_time: str | None
    reason: str
    status: str
    decision_note: str | None
    decided_at: datetime | None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class AwardTierCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40, pattern=r"^[a-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=80)
    points_required: int = Field(ge=0, le=1000000)


class AwardRuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    metric: str = Field(min_length=2, max_length=40)
    threshold: Decimal = Field(gt=0)
    evaluation_period: Literal["daily", "weekly", "monthly", "quarterly"]
    points: int = Field(ge=1, le=100000)
    is_automatic: bool = False


class AwardIssueCreate(BaseModel):
    employee_id: int
    rule_id: int
    period_key: str = Field(min_length=4, max_length=40)
    reason: str = Field(min_length=3, max_length=1000)


class EmployeeCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    temporary_password: str = Field(min_length=12, max_length=128)
    role: Literal["employee", "manager", "hr"] = "employee"
    department: str | None = Field(default=None, max_length=100)
    designation: str | None = Field(default=None, max_length=120)
    manager_id: int | None = None


class EmployeeResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    department: str | None
    designation: str | None
    manager_id: int | None
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class LeaveTypeResponse(BaseModel):
    id: int
    name: str
    annual_allowance: Decimal
    is_paid: bool
    model_config = ConfigDict(from_attributes=True)


class AttendanceTeamResponse(BaseModel):
    id: int
    employee_id: int
    employee_name: str
    department: str | None
    work_date: date
    check_in_at: datetime
    check_out_at: datetime | None
    working_minutes: int | None
    status: str


class AwardTierResponse(BaseModel):
    id: int
    code: str
    name: str
    points_required: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class AwardRuleResponse(BaseModel):
    id: int
    name: str
    metric: str
    threshold: Decimal
    evaluation_period: str
    points: int
    is_automatic: bool
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class AwardIssuanceResponse(BaseModel):
    id: int
    employee_id: int
    rule_id: int | None
    tier_id: int | None
    period_key: str
    points: int
    reason: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
