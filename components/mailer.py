"""Send email through Gmail SMTP (no third-party email service needed).

Settings come from .streamlit/secrets.toml under [email], or from environment variables of the same
name in capitals (GMAIL_USER, GMAIL_APP_PASSWORD, TEAM_EMAIL, SEND_CONFIRMATION).
The password must be a Google "App password", never the normal Gmail password.
"""
from __future__ import annotations

import os
import re
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr

import streamlit as st

SMTP_HOST, SMTP_PORT, TIMEOUT = "smtp.gmail.com", 465, 20
_EMAIL = re.compile(r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")


def _clean(value: str) -> str:
    """Single line only: stops header injection through subject / address fields."""
    return re.sub(r"[\r\n]+", " ", str(value)).strip()


def _section() -> dict:
    try:
        return dict(st.secrets.get("email", {}))
    except Exception:  # no secrets file yet
        return {}


def _get(key: str, default: str = "") -> str:
    sec = _section()
    return str(sec.get(key) or os.environ.get(key.upper()) or default).strip()


def mail_settings() -> dict:
    return {
        "gmail_user": _get("gmail_user"),
        "team_email": _get("team_email") or _get("gmail_user"),
        "send_confirmation": _get("send_confirmation", "true").lower() in ("1", "true", "yes", "on"),
        "configured": bool(_get("gmail_user") and _get("gmail_app_password")),
    }


def send_email(to: str, subject: str, body: str, reply_to: str | None = None) -> tuple[bool, str]:
    """Return (sent, error_message). Never raises; the caller shows the error to the admin only."""
    user = _get("gmail_user")
    password = re.sub(r"\s+", "", _get("gmail_app_password"))
    to, subject = _clean(to), _clean(subject)
    if not user or not password:
        return False, "Email is not configured. Add gmail_user and gmail_app_password to .streamlit/secrets.toml."
    if not _EMAIL.match(to):
        return False, f"Invalid recipient address: {to!r}"

    msg = EmailMessage()
    msg["From"] = formataddr(("MandiMind", user))
    msg["To"] = to
    msg["Subject"] = subject
    if reply_to and _EMAIL.match(_clean(reply_to)):
        msg["Reply-To"] = _clean(reply_to)
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ssl.create_default_context(), timeout=TIMEOUT) as smtp:
            smtp.login(user, password)
            smtp.send_message(msg)
        return True, ""
    except smtplib.SMTPAuthenticationError:
        return False, ("Gmail rejected the login. Use a 16-character App password (2-Step Verification must be on), "
                       "not the normal Gmail password.")
    except smtplib.SMTPRecipientsRefused:
        return False, "Gmail refused the recipient address."
    except (smtplib.SMTPException, OSError) as exc:
        return False, f"Could not send: {exc}"
