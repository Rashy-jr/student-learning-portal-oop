
import getpass
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database import connect_to_database
from services.auth_services import hash_password


def reset_all_passwords():

    print("\nSTUDENT LEARNING PORTAL")
    print("RESET DEMO ACCOUNT PASSWORDS")
    print("--------------------------------")

    password = getpass.getpass("Enter your new password: ")
    confirm = getpass.getpass("Confirm your new password: ")

    if len(password) < 10:
        print("Password must contain at least 10 characters.")
        return

    if password != confirm:
        print("Passwords do not match.")
        return

    connection = connect_to_database()

    if connection is None:
        print("Database connection failed.")
        return

    try:
        cursor = connection.cursor()

        new_hash = hash_password(password)

        cursor.execute("""
            UPDATE users
            SET password_hash = %s
            WHERE email IN (
                'abdul@student.com',
                'samuel@student.com',
                'mary@student.com',
                'john@lecturer.com',
                'sarah@lecturer.com',
                'david@admin.com'
            );
        """, (new_hash,))

        updated_accounts = cursor.rowcount
        connection.commit()

        print(f"\nSuccessfully updated {updated_accounts} accounts.")

        cursor.close()

    except Exception as error:
        connection.rollback()
        print("Password reset failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    reset_all_passwords()
