from datetime import date
import pytest
from pydantic import ValidationError
from app.schemas import LeaveCreate, PermissionCreate, WellnessGoalCreate


def test_leave_end_date_must_not_precede_start_date():
    with pytest.raises(ValidationError):
        LeaveCreate(leave_type_id=1, start_date=date(2026, 12, 20), end_date=date(2026, 12, 19), reason="Family event")


def test_permission_requires_valid_time_format():
    with pytest.raises(ValidationError):
        PermissionCreate(request_type="late_arrival", request_date=date(2026, 12, 20), start_time="9am", end_time="10am", reason="Appointment")


def test_department_wellness_goal_requires_department():
    with pytest.raises(ValidationError):
        WellnessGoalCreate(metric="steps", target_value=8000, unit="steps", period="daily", scope="department", starts_on=date(2026, 12, 1))


def test_individual_wellness_goal_requires_employee():
    with pytest.raises(ValidationError):
        WellnessGoalCreate(metric="sleep", target_value=8, unit="hours", period="daily", scope="individual", starts_on=date(2026, 12, 1))
