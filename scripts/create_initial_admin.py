from datetime import datetime, timezone
from getpass import getpass
from uuid import uuid4

from sqlalchemy import func, select

from app.auth.security import hash_password
from app.core.enums import UserRole
from app.database.session import SessionLocal
from app.features.customers.model import User


def create_initial_admin():

    db = SessionLocal()

    try:
        # Check whether an admin already exists
        existing_admin = db.scalar(
            select(User).where(User.role == UserRole.ADMIN)
        )

        if existing_admin:
            print("An admin account already exists.")
            return

        name = input("Enter admin name: ").strip()
        email = input("Enter admin email: ").strip().lower()

        if len(name) < 2:
            print("Name must contain at least 2 characters.")
            return

        # Check whether this email already exists in users
        existing_user = db.scalar(
            select(User).where(
                func.lower(User.email) == email
            )
        )

        if existing_user:
            print("An employee with this email already exists.")
            return

        password = getpass("Enter admin password: ")
        confirm_password = getpass("Confirm admin password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if len(password.encode("utf-8")) > 72:
            print("Password must not exceed 72 UTF-8 bytes.")
            return

        admin = User(
            user_id=f"emp_{uuid4().hex[:12]}",
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("\nAdmin account created successfully!")
        print(f"Admin ID: {admin.user_id}")
        print(f"Admin Email: {admin.email}")
        print(f"Admin Role: {admin.role.value}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_initial_admin()