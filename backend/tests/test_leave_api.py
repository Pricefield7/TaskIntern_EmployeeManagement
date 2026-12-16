from datetime import date, timedelta
from app.core.security import create_access_token
from app.models import Company, LeaveRequest, LeaveType, User


def user_for(db, company, email, role):
    user = User(company_id=company.id, full_name=email.split("@")[0], email=email,
                password_hash="unused", role=role, is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def headers(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def setup_company(db, name):
    company = Company(name=name, slug=name.lower())
    db.add(company)
    db.commit()
    db.refresh(company)
    leave_type = LeaveType(company_id=company.id, name="Annual leave", annual_allowance=12, is_paid=True)
    db.add(leave_type)
    db.commit()
    db.refresh(leave_type)
    return company, leave_type


def test_leave_types_are_company_scoped(client, test_db):
    alpha, alpha_type = setup_company(test_db, "Alpha")
    setup_company(test_db, "Beta")
    employee = user_for(test_db, alpha, "employee@alpha.example", "employee")

    response = client.get("/api/v1/leave-types", headers=headers(employee))

    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [alpha_type.id]


def test_employee_cannot_request_leave_using_another_company_type(client, test_db):
    alpha, _ = setup_company(test_db, "Alpha")
    beta, beta_type = setup_company(test_db, "Beta")
    employee = user_for(test_db, alpha, "employee@alpha.example", "employee")

    response = client.post(
        "/api/v1/leave-requests",
        headers=headers(employee),
        json={
            "leave_type_id": beta_type.id,
            "start_date": (date.today() + timedelta(days=1)).isoformat(),
            "end_date": (date.today() + timedelta(days=2)).isoformat(),
            "reason": "Family commitment",
        },
    )

    assert response.status_code == 404
    assert test_db.query(LeaveRequest).count() == 0


def test_employee_can_submit_and_cancel_own_pending_leave(client, test_db):
    company, leave_type = setup_company(test_db, "Alpha")
    employee = user_for(test_db, company, "employee@alpha.example", "employee")
    payload = {
        "leave_type_id": leave_type.id,
        "start_date": (date.today() + timedelta(days=1)).isoformat(),
        "end_date": (date.today() + timedelta(days=2)).isoformat(),
        "reason": "Family commitment",
    }

    created = client.post("/api/v1/leave-requests", headers=headers(employee), json=payload)
    assert created.status_code == 201
    request_id = created.json()["id"]

    cancelled = client.post(f"/api/v1/leave-requests/{request_id}/cancel", headers=headers(employee))
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
