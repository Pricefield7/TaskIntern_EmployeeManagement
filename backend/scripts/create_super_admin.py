"""Create the first platform administrator interactively.

Run from backend/: python -m scripts.create_super_admin
"""
from getpass import getpass
from sqlalchemy import select
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import User


def main() -> None:
    email = input("Platform admin email: ").strip().lower()
    full_name = input("Full name: ").strip()
    password = getpass("Password (minimum 12 characters): ")
    if len(password) < 12:
        raise SystemExit("Password must contain at least 12 characters.")
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email, User.role == "super_admin"))
        if existing:
            raise SystemExit("A platform administrator with this email already exists.")
        db.add(User(company_id=None, full_name=full_name, email=email,
                    password_hash=hash_password(password), role="super_admin", is_active=True))
        db.commit()
        print(f"Created platform administrator: {email}")


if __name__ == "__main__":
    main()
