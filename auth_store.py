import hashlib
import hmac
import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).with_name(".auth_users.sqlite3")
PASSWORD_ITERATIONS = 310000
ACCOUNT_TABLE_SQL = (
    "CREATE TABLE IF NOT EXISTS accounts ("
    "email TEXT PRIMARY KEY, full_name TEXT NOT NULL DEFAULT '', "
    "salt TEXT NOT NULL, "
    "password_hash TEXT NOT NULL, created_at TEXT NOT NULL)"
)
EMAIL_PATTERN = re.compile(
    r"^[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?"
    r"(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$",
    re.IGNORECASE,
)


# Normalize an email address and reject invalid formats.
def normalize_email(email):
    normalized = str(email).strip().lower()
    if len(normalized) > 254 or not EMAIL_PATTERN.fullmatch(normalized):
        raise ValueError("Enter a valid email address.")
    return normalized


def normalize_full_name(full_name):
    normalized = " ".join(str(full_name or "").split())
    if not normalized:
        raise ValueError("Enter your full name.")
    if len(normalized) > 80:
        raise ValueError("Full name must be 80 characters or fewer.")
    return normalized


# Validate password length before creating or checking an account.
def validate_password(password):
    if len(password) < 8:
        raise ValueError("Use a password with at least 8 characters.")
    if len(password) > 128:
        raise ValueError("Password must be 128 characters or fewer.")


# Hash a password using a new random salt for the account.
def hash_password(password, salt=None):
    salt_bytes = salt or secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        PASSWORD_ITERATIONS,
    )
    return salt_bytes.hex(), password_hash.hex()


def ensure_account_table(connection):
    connection.execute(ACCOUNT_TABLE_SQL)
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(accounts)")
    }
    if "full_name" not in columns:
        connection.execute(
            "ALTER TABLE accounts "
            "ADD COLUMN full_name TEXT NOT NULL DEFAULT ''"
        )
        connection.commit()


# Save a new account without ever storing its plain-text password.
def create_account(email, password, full_name):
    normalized_email = normalize_email(email)
    normalized_full_name = normalize_full_name(full_name)
    validate_password(password)
    salt, password_hash = hash_password(password)
    try:
        with closing(sqlite3.connect(DB_PATH, timeout=10)) as connection:
            ensure_account_table(connection)
            connection.execute(
                "INSERT INTO accounts "
                "(email, full_name, salt, password_hash, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    normalized_email,
                    normalized_full_name,
                    salt,
                    password_hash,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            connection.commit()
    except sqlite3.IntegrityError as error:
        raise ValueError("An account with this email already exists.") from error
    return normalized_email


# Check credentials using a constant-time comparison and a generic failure.
def authenticate_user(email, password):
    if not isinstance(password, str) or len(password) > 128:
        return None
    try:
        normalized_email = normalize_email(email)
    except ValueError:
        normalized_email = ""

    with closing(sqlite3.connect(DB_PATH, timeout=10)) as connection:
        ensure_account_table(connection)
        account = connection.execute(
            "SELECT salt, password_hash FROM accounts WHERE email = ?",
            (normalized_email,),
        ).fetchone()

    if account is None:
        hash_password(password or "", b"ai-interviewer-dummy")
        return None

    salt = bytes.fromhex(account[0])
    _, supplied_hash = hash_password(password, salt)
    if not hmac.compare_digest(supplied_hash, account[1]):
        return None
    return normalized_email
