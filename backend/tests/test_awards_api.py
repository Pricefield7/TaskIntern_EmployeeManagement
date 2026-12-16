from app.core.security import create_access_token
from app.models import Company, User


def make_user(db, company, email, role):
    user = User(company_id=company.id, full_name=email.split("@")[0], email=email,
                password_hash="unused", role=role, is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def headers(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def test_hr_can_issue_award_once_per_employee_rule_and_period(client, test_db):
    company = Company(name="Alpha", slug="alpha")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    hr = make_user(test_db, company, "hr@alpha.example", "hr")
    employee = make_user(test_db, company, "alex@alpha.example", "employee")

    rule = client.post("/api/v1/awards/rules", headers=headers(hr), json={
        "name": "Weekly steps goal",
        "metric": "steps",
        "threshold": 50000,
        "evaluation_period": "weekly",
        "points": 100,
        "is_automatic": False,
    })
    assert rule.status_code == 201

    payload = {"employee_id": employee.id, "rule_id": rule.json()["id"],
               "period_key": "2026-W51", "reason": "Completed the weekly target"}
    issued = client.post("/api/v1/awards/issue", headers=headers(hr), json=payload)
    assert issued.status_code == 201
    assert issued.json()["points"] == 100

    duplicate = client.post("/api/v1/awards/issue", headers=headers(hr), json=payload)
    assert duplicate.status_code == 409


def test_employee_cannot_create_award_rule(client, test_db):
    company = Company(name="Beta", slug="beta")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    employee = make_user(test_db, company, "alex@beta.example", "employee")

    response = client.post("/api/v1/awards/rules", headers=headers(employee), json={
        "name": "Weekly steps goal", "metric": "steps", "threshold": 50000,
        "evaluation_period": "weekly", "points": 100,
    })

    assert response.status_code == 403
