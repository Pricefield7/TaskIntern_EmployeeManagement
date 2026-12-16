from app.core.security import create_access_token, verify_password
from app.models import Company, LeaveType, User


def make_super_admin(db):
    user = User(company_id=None, full_name="Platform Admin", email="platform@example.com",
                password_hash="unused", role="super_admin", is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def test_super_admin_onboards_company_and_first_admin_atomically(client, test_db):
    admin = make_super_admin(test_db)

    response = client.post("/api/v1/admin/companies", headers=auth(admin), json={
        "name": "Northwind Labs",
        "slug": "northwind-labs",
        "plan_code": "business",
        "admin_name": "Taylor Admin",
        "admin_email": "taylor@northwind.example",
        "admin_password": "A-long-temporary-password-123",
    })

    assert response.status_code == 201
    company = test_db.query(Company).filter_by(slug="northwind-labs").one()
    first_admin = test_db.query(User).filter_by(email="taylor@northwind.example").one()
    assert first_admin.company_id == company.id
    assert first_admin.role == "company_admin"
    assert verify_password("A-long-temporary-password-123", first_admin.password_hash)
    assert test_db.query(LeaveType).filter_by(company_id=company.id).count() == 3


def test_company_admin_cannot_access_platform_onboarding(client, test_db):
    company = Company(name="Alpha", slug="alpha")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    user = User(company_id=company.id, full_name="Company Admin", email="admin@alpha.example",
                password_hash="unused", role="company_admin", is_active=True)
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    response = client.post("/api/v1/admin/companies", headers=auth(user), json={
        "name": "Other Workspace", "slug": "other-workspace", "plan_code": "starter",
        "admin_name": "Other Admin", "admin_email": "admin@other.example",
        "admin_password": "A-long-temporary-password-123",
    })

    assert response.status_code == 403
    assert test_db.query(Company).count() == 1


def test_suspended_company_users_cannot_access_workspace(client, test_db):
    company = Company(name="Suspended", slug="suspended", status="suspended")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    employee = User(company_id=company.id, full_name="Alex", email="alex@suspended.example",
                    password_hash="unused", role="employee", is_active=True)
    test_db.add(employee)
    test_db.commit()
    test_db.refresh(employee)

    response = client.get("/api/v1/attendance/me", headers=auth(employee))

    assert response.status_code == 403
