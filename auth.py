
import os
import hashlib
import secrets
import time

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
    raise ValueError("Supabase credentials are missing.")

supabase = create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)

TOKEN_EXPIRY = 7 * 24 * 60 * 60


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
        supabase.table("users").insert({
            "username": username,
            "password_hash": password_hash,
            "salt": salt
        }).execute()

        return True, "Account created successfully!"

    except Exception as error:
        if "23505" in str(error) or "duplicate key" in str(error).lower():
            return False, "Username already exists."
        raise


def login_user(username, password):
    username = username.strip().lower()

    result = (
        supabase.table("users")
        .select("id, password_hash, salt")
        .eq("username", username)
        .limit(1)
        .execute()
    )

    if not result.data:
        return None

    user = result.data[0]

    entered_hash = hash_password(password, user["salt"])

    if not secrets.compare_digest(
        entered_hash,
        user["password_hash"]
    ):
        return None

    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expiry = int(time.time()) + TOKEN_EXPIRY

    supabase.table("sessions").insert({
        "token_hash": token_hash,
        "user_id": user["id"],
        "expires_at": expiry
    }).execute()

    return token


def get_user_from_token(token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    result = (
        supabase.table("sessions")
        .select("user_id, expires_at")
        .eq("token_hash", token_hash)
        .limit(1)
        .execute()
    )

    if not result.data:
        return None

    session = result.data[0]

    if session["expires_at"] < int(time.time()):
        supabase.table("sessions").delete().eq(
            "token_hash", token_hash
        ).execute()

        return None

    return session["user_id"]
