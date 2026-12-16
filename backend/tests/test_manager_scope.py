from datetime import date, timedelta
from app.core.security import create_access_token
from app.models import Company, LeaveRequest, LeaveType, PermissionRequest, User


def make_user(db, company, email, role="employee", manager_id=None):
    user = User(company_id=company.id, full_name=email.split("@")[0], email=email,
                password_hash="unused", role=role, manager_id=manager_id, is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def test_manager_only_sees_direct_report_leave_and_permission_requests(client, test_db):
    company = Company(name="Alpha", slug="alpha")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    manager = make_user(test_db, company, "manager@alpha.example", role="manager")
    report = make_user(test_db, company, "report@alpha.example", manager_id=manager.id)
    other = make_user(test_db, company, "other@alpha.example")
    leave_type = LeaveType(company_id=company.id, name="Annual leave", annual_allowance=12, is_paid=True)
    test_db.add(leave_type)
    test_db.commit()
    test_db.refresh(leave_type)

    report_leave = LeaveRequest(company_id=company.id, employee_id=report.id, leave_type_id=leave_type.id,
                                start_date=date.today()+timedelta(days=2), end_date=date.today()+timedelta(days=2),
                                reason="Family", status="pending")
    other_leave = LeaveRequest(company_id=company.id, employee_id=other.id, leave_type_id=leave_type.id,
                               start_date=date.today()+timedelta(days=3), end_date=date.today()+timedelta(days=3),
                               reason="Travel", status="pending")
    report_permission = PermissionRequest(company_id=company.id, employee_id=report.id,
                                           request_type="late_arrival", request_date=date.today()+timedelta(days=1),
                                           reason="Appointment", status="pending")
    other_permission = PermissionRequest(company_id=company.id, employee_id=other.id,
                                         request_type="early_departure", request_date=date.today()+timedelta(days=1),
                                         reason="Personal", status="pending")
    test_db.add_all([report_leave, other_leave, report_permission, other_permission])
    test_db.commit()

    people_response = client.get("/api/v1/employees", headers=auth(manager))
    leave_response = client.get("/api/v1/leave-requests", headers=auth(manager))
    permission_response = client.get("/api/v1/permissions", headers=auth(manager))

    assert people_response.status_code == 200
    assert [row["email"] for row in people_response.json()] == ["report@alpha.example"]
    assert leave_response.status_code == 200
    assert [row["id"] for row in leave_response.json()] == [report_leave.id]
    assert permission_response.status_code == 200
    assert [row["id"] for row in permission_response.json()] == [report_permission.id]

    forbidden_decision = client.post(
        f"/api/v1/leave-requests/{other_leave.id}/decision",
        headers=auth(manager),
        json={"status": "approved"},
    )
    assert forbidden_decision.status_code == 404
