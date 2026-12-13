
from getpass import getpass

from sqlalchemy import func, select

from app.auth.security import hash_password
from app.database.session import SessionLocal
from app.features.customers.model import Customer, User


def set_account_password():
    db = SessionLocal()

    try:
        account_type = input(
            "Account type (customer/employee): "
        ).strip().lower()

        if account_type not in ["customer", "employee"]:
            print("Invalid account type.")
            return

        email = input("Enter account email: ").strip().lower()

        if account_type == "customer":
            accounts = db.scalars(
                select(Customer).where(
                    func.lower(Customer.email) == email
                )
            ).all()

            if len(accounts) > 1:
                print("Multiple customers found with this email.")
                return

            account = accounts[0] if accounts else None

        else:
            account = db.scalar(
                select(User).where(
                    func.lower(User.email) == email
                )
            )

        if not account:
            print("Account not found.")
            return

        password = getpass("Enter new password: ")
        confirm_password = getpass("Confirm new password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if len(password.encode("utf-8")) > 72:
            print("Password must not exceed 72 UTF-8 bytes.")
            return

        account.password_hash = hash_password(password)

        db.commit()

        print(f"Password successfully updated for {email}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    set_account_password()
