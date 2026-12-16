from app.core.security import create_access_token, verify_password
from app.models import Company, User


def make_user(db, company, email, role="hr"):
    user = User(
        company_id=company.id,
        full_name=email.split("@")[0].title(),
        email=email,
        password_hash="unused",
        role=role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_header(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def test_employee_directory_is_scoped_to_authenticated_company(client, test_db):
    company_a = Company(name="Alpha", slug="alpha")
    company_b = Company(name="Beta", slug="beta")
    test_db.add_all([company_a, company_b])
    test_db.commit()
    test_db.refresh(company_a)
    test_db.refresh(company_b)
    hr = make_user(test_db, company_a, "hr@alpha.example")
    make_user(test_db, company_a, "alex@alpha.example", role="employee")
    make_user(test_db, company_b, "secret@beta.example", role="employee")

    response = client.get("/api/v1/employees", headers=auth_header(hr))

    assert response.status_code == 200
    assert {row["email"] for row in response.json()} == {"hr@alpha.example", "alex@alpha.example"}


def test_hr_can_create_employee_and_password_is_hashed(client, test_db):
    company = Company(name="Alpha", slug="alpha")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    hr = make_user(test_db, company, "hr@alpha.example")

    response = client.post(
        "/api/v1/employees",
        headers=auth_header(hr),
        json={
            "full_name": "Alex Morgan",
            "email": "alex@alpha.example",
            "temporary_password": "A-long-temporary-password-123",
            "role": "employee",
            "department": "Engineering",
            "designation": "Developer",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "alex@alpha.example"
    created = test_db.query(User).filter_by(email="alex@alpha.example").one()
    assert created.company_id == company.id
    assert created.password_hash != "A-long-temporary-password-123"
    assert verify_password("A-long-temporary-password-123", created.password_hash)


def test_manager_cannot_create_employee(client, test_db):
    company = Company(name="Alpha", slug="alpha")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    manager = make_user(test_db, company, "manager@alpha.example", role="manager")

    response = client.post(
        "/api/v1/employees",
        headers=auth_header(manager),
        json={
            "full_name": "New Employee",
            "email": "new@alpha.example",
            "temporary_password": "A-long-temporary-password-123",
        },
    )

    assert response.status_code == 403


def test_employee_directory_requires_authentication(client):
    response = client.get("/api/v1/employees")
    assert response.status_code == 401
