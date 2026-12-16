from datetime import date
from app.core.security import create_access_token
from app.models import Company, User, WellnessGoal


def make_user(db, company, email, role="employee", department=None):
    user = User(company_id=company.id, full_name=email.split("@")[0], email=email,
                password_hash="unused", role=role, department=department, is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth(user):
    token = create_access_token(user_id=user.id, company_id=user.company_id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def add_goal(db, company, metric, scope, department=None, employee_id=None):
    goal = WellnessGoal(company_id=company.id, metric=metric, target_value=5000, unit="steps",
                        period="daily", scope=scope, department=department,
                        employee_id=employee_id, starts_on=date.today(), is_active=True)
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


def test_employee_only_sees_company_department_and_own_wellness_goals(client, test_db):
    company = Company(name="Alpha", slug="alpha")
    test_db.add(company)
    test_db.commit()
    test_db.refresh(company)
    employee = make_user(test_db, company, "alex@alpha.example", department="Engineering")
    other = make_user(test_db, company, "sam@alpha.example", department="Design")
    company_goal = add_goal(test_db, company, "steps", "company")
    department_goal = add_goal(test_db, company, "sleep", "department", department="Engineering")
    own_goal = add_goal(test_db, company, "water", "individual", employee_id=employee.id)
    add_goal(test_db, company, "workouts", "department", department="Design")
    add_goal(test_db, company, "calories", "individual", employee_id=other.id)

    response = client.get("/api/v1/wellness/goals", headers=auth(employee))

    assert response.status_code == 200
    assert {row["id"] for row in response.json()} == {company_goal.id, department_goal.id, own_goal.id}
