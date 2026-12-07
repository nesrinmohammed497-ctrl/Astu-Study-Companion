
import sqlite3
import hashlib
import secrets
import time

DATABASE = "users.db"
TOKEN_EXPIRY = 7 * 24 * 60 * 60


def get_connection():
    return sqlite3.connect(DATABASE)


def initialize_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at INTEGER NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    ).hex()


def register_user(username, password):

    username = username.strip().lower()

    if len(username) < 3:
        return False, "Username must have at least 3 characters."

    if len(password) < 8:
        return False, "Password must have at least 8 characters."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO users (username, password_hash, salt)
                VALUES (?, ?, ?)
                """,
                (username, password_hash, salt)
            )

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Username already exists."


def login_user(username, password):

    username = username.strip().lower()

    with get_connection() as connection:

        user = connection.execute(
            """
            SELECT id, password_hash, salt
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

    if not user:
        return None

    user_id, stored_hash, salt = user

    entered_hash = hash_password(password, salt)

    if not secrets.compare_digest(entered_hash, stored_hash):
        return None

    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expiry = int(time.time()) + TOKEN_EXPIRY

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO sessions (token_hash, user_id, expires_at)
            VALUES (?, ?, ?)
            """,
            (token_hash, user_id, expiry)
        )

    return token


def get_user_from_token(token):

    token_hash = hashlib.sha256(token.encode()).hexdigest()

    with get_connection() as connection:

        session = connection.execute(
            """
            SELECT user_id, expires_at
            FROM sessions
            WHERE token_hash = ?
            """,
            (token_hash,)
        ).fetchone()

    if not session:
        return None

    user_id, expiry = session

    if expiry < int(time.time()):
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM sessions WHERE token_hash = ?",
                (token_hash,)
            )
        return None

    return user_id


initialize_database()
