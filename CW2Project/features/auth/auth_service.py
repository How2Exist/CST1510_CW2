import re

from config import MAX_PASSWORD_BYTES, MIN_PASSWORD_LEN

from .database import create_user, get_user
from .security import hash_password, verify_password

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")


def register(username: str, password: str, confirm: str) -> tuple[bool, str]:
    username = username.strip()
    if not _USERNAME_RE.match(username):
        return False, "Username must be 3-32 characters: letters, numbers, _ . -"
    if len(password) < MIN_PASSWORD_LEN:
        return False, f"Password must be at least {MIN_PASSWORD_LEN} characters."
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        return False, f"Password is too long (max {MAX_PASSWORD_BYTES} bytes)."
    if password != confirm:
        return False, "Passwords do not match."
    if not create_user(username, hash_password(password)):
        return False, "An account with this username already exists."
    return True, "Account created. You can log in now."


def authenticate(username: str, password: str) -> tuple[bool, str, str | None]:
    username = username.strip()
    if not username or not password:
        return False, "Enter your username and password.", None
    user = get_user(username)
    if user is None:
        return False, "This account doesn't exist.", None
    if not verify_password(password, user["password_hash"]):
        return False, "Incorrect password.", None
    return True, "Logged in.", user["username"]
