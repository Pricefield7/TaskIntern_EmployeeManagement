from datetime import date, datetime, timezone
from app.core.security import create_access_token
from app.models import AttendanceRecord, Company, User


def make_user(db, company, email, role="hr"):
    user = User(company_id=company.id, full_name=email.split("@")[0], email=email,
                password_hash="unused", role=role, is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def headers(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def test_team_attendance_is_scoped_to_company(client, test_db):
    alpha = Company(name="Alpha", slug="alpha")
    beta = Company(name="Beta", slug="beta")
    test_db.add_all([alpha, beta])
    test_db.commit()
    test_db.refresh(alpha)
    test_db.refresh(beta)
    hr = make_user(test_db, alpha, "hr@alpha.example")
    alpha_employee = make_user(test_db, alpha, "alex@alpha.example", role="employee")
    beta_employee = make_user(test_db, beta, "sam@beta.example", role="employee")
    now = datetime.now(timezone.utc)
    for company, employee in [(alpha, alpha_employee), (beta, beta_employee)]:
        test_db.add(AttendanceRecord(company_id=company.id, employee_id=employee.id,
                                    work_date=date.today(), check_in_at=now, status="present"))
    test_db.commit()

    response = client.get("/api/v1/attendance", headers=headers(hr))

    assert response.status_code == 200
    assert [row["employee_name"] for row in response.json()] == ["alex"]
