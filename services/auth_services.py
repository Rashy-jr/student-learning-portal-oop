
# services/auth_service.py

import hashlib
import hmac
import secrets

from database import connect_to_database


# Password hashing configuration
HASH_ALGORITHM = "sha256"
ITERATIONS = 600_000


def hash_password(password):
    """
    Create a secure salted password hash.
    """

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        HASH_ALGORITHM,
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"pbkdf2_sha256${ITERATIONS}"
        f"${salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_hash):
    """
    Verify a password against its stored hash.
    """

    try:
        algorithm, iterations, salt, expected_hash = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            HASH_ALGORITHM,
            password.encode("utf-8"),
            bytes.fromhex(salt),
            int(iterations)
        )

        return hmac.compare_digest(
            calculated_hash.hex(),
            expected_hash
        )

    except (ValueError, TypeError):
        return False


def authenticate_user(email, password):
    """
    Authenticate a user using PostgreSQL.

    Returns user information if successful.
    Returns None if authentication fails.
    """

    connection = connect_to_database()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                user_id,
                first_name,
                last_name,
                email,
                password_hash,
                role,
                is_active
            FROM users
            WHERE LOWER(email) = LOWER(%s);
            """,
            (email.strip(),)
        )

        user = cursor.fetchone()

        cursor.close()

        if user is None:
            return None

        (
            user_id,
            first_name,
            last_name,
            user_email,
            stored_hash,
            role,
            is_active
        ) = user

        if not is_active:
            return None

        if not verify_password(password, stored_hash):
            return None

        return {
            "user_id": user_id,
            "first_name": first_name,
            "last_name": last_name,
            "email": user_email,
            "role": role,
        }

    except Exception as error:
        print("Authentication error:", error)
        return None

    finally:
        connection.close()
