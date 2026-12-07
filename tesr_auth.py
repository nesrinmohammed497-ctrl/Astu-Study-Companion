
from auth import register_user, login_user, get_user_from_token

# Register a test account
success, message = register_user(
    "student123",
    "StudyPassword123"
)

print("Registration:", message)

# Login
token = login_user(
    "student123",
    "StudyPassword123"
)

print("Login successful:", token is not None)

# Verify token
if token:
    user_id = get_user_from_token(token)
    print("Authenticated user ID:", user_id)
