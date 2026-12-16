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
