"""Local account handling: salted PBKDF2 password hashes, roles, session helpers."""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import time
import uuid

import streamlit as st

from components import store

USERS_FILE = "users.json"
ROLES = ["farmer", "trader", "buyer"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ITERATIONS = 200_000
# Accounts with these emails can open the Admin page (contact-form inbox).
# Register this account yourself FIRST, before the site is shared with anyone else.
ADMIN_EMAILS = {"mandimind.support@gmail.com"}
MAX_ATTEMPTS = 5
LOCK_SECONDS = 60


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iters, salt_hex, hash_hex = stored.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iters))
        return hmac.compare_digest(dk.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def register_user(name: str, email: str, phone: str, city: str, role: str, password: str) -> tuple[bool, str]:
    name, email, phone, city = name.strip(), email.strip().lower(), phone.strip(), city.strip()
    if len(name) < 2:
        return False, "Please enter your full name."
    if not EMAIL_RE.match(email):
        return False, "Please enter a valid email address."
    if role not in ROLES:
        return False, "Please choose a valid role."
    if phone and not re.fullmatch(r"[0-9+\-\s]{7,20}", phone):
        return False, "Phone number may contain only digits, spaces, + and -."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    def _add(users: list) -> tuple[bool, str]:
        if any(u["email"] == email for u in users):
            return False, "An account with this email already exists."
        users.append({
            "id": uuid.uuid4().hex,
            "name": name,
            "email": email,
            "phone": phone,
            "city": city,
            "role": role,
            "status": "active",
            "password_hash": hash_password(password),
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        })
        return True, "Account created. You can now log in."

    return store.update(USERS_FILE, [], _add)


def login_user(email: str, password: str) -> tuple[bool, str]:
    now = time.time()
    if st.session_state.get("_lock_until", 0) > now:
        return False, "Too many failed attempts. Please wait a minute and try again."
    email = email.strip().lower()
    users = store.read(USERS_FILE, [])
    user = next((u for u in users if u["email"] == email), None)
    ok = bool(user) and user.get("status") == "active" and verify_password(password, user["password_hash"])
    if not ok:
        st.session_state["_fails"] = st.session_state.get("_fails", 0) + 1
        if st.session_state["_fails"] >= MAX_ATTEMPTS:
            st.session_state["_lock_until"] = now + LOCK_SECONDS
            st.session_state["_fails"] = 0
        return False, "Incorrect email or password."
    st.session_state["_fails"] = 0
    st.session_state["user"] = {k: user[k] for k in ("id", "name", "email", "role", "city", "phone")}
    return True, f"Welcome back, {user['name']}."


def current_user() -> dict | None:
    return st.session_state.get("user")


def is_admin(user: dict | None = None) -> bool:
    user = user or current_user()
    return bool(user) and user["email"].strip().lower() in ADMIN_EMAILS


def logout() -> None:
    st.session_state.pop("user", None)


def require_login(roles: list[str] | None = None) -> dict | None:
    """Return the user if logged in (and allowed); otherwise show a message and return None."""
    user = current_user()
    if not user:
        st.info("Please log in to use this feature.")
        st.page_link("pages/login.py", label="Go to Login")
        return None
    if roles and user["role"] not in roles:
        st.warning(f"This action is available to: {', '.join(roles)}. Your role is {user['role']}.")
        return None
    return user
