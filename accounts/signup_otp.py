"""Email OTP for teacher signup verification."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail

SESSION_KEY = 'signup_pending'
MAX_OTP_SENDS = 5
OTP_TTL_SECONDS = 10 * 60  # 10 minutes


def _otp_hash(code: str) -> str:
    key = settings.SECRET_KEY.encode()
    return hmac.new(key, code.encode(), hashlib.sha256).hexdigest()


def _generate_otp() -> str:
    return f'{secrets.randbelow(1_000_000):06d}'


def _mask_email(email: str) -> str:
    local, _, domain = email.partition('@')
    if len(local) <= 2:
        masked = '*' * len(local)
    else:
        masked = local[0] + '*' * (len(local) - 2) + local[-1]
    return f'{masked}@{domain}'


def send_signup_otp_email(email: str, otp: str) -> None:
    subject = 'નોંધણી OTP — શાળા દસ્તાવેજ સ્વચાલન'
    message = f"""નમસ્તે,

તમારી નોંધણી પૂર્ણ કરવા માટે OTP:

{otp}

આ OTP 10 મિનિટ માટે માન્ય છે. કોઈએ માંગ્યું ન હોય તો આ ઈમેલ અવગણો.

- શાળા દસ્તાવેજ સ્વચાલન સિસ્ટમ
"""
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )


def start_signup_verification(request, username: str, email: str, password: str) -> None:
    """Store pending signup in session and email first OTP."""
    otp = _generate_otp()
    request.session[SESSION_KEY] = {
        'username': username,
        'email': email,
        'password': make_password(password),
        'otp_hash': _otp_hash(otp),
        'otp_sent_count': 1,
        'otp_expires': time.time() + OTP_TTL_SECONDS,
    }
    request.session.modified = True
    send_signup_otp_email(email, otp)


def get_pending_signup(request) -> dict | None:
    return request.session.get(SESSION_KEY)


def clear_pending_signup(request) -> None:
    request.session.pop(SESSION_KEY, None)
    request.session.modified = True


def verify_otp(request, code: str) -> bool:
    pending = get_pending_signup(request)
    if not pending:
        return False
    if time.time() > pending.get('otp_expires', 0):
        return False
    return hmac.compare_digest(pending['otp_hash'], _otp_hash(code.strip()))


def resend_otp(request) -> tuple[bool, str]:
    """
    Send a new OTP. Returns (ok, error_message).
    error_message is Gujarati when ok is False.
    """
    pending = get_pending_signup(request)
    if not pending:
        return False, 'સત્ર સમાપ્ત. ફરી નોંધણી કરો.'

    if pending.get('otp_sent_count', 0) >= MAX_OTP_SENDS:
        return False, 'OTP 5 વાર મોકલાઈ ચૂક્યો. ફરી નોંધણી પેજ પર જાઓ.'

    otp = _generate_otp()
    pending['otp_hash'] = _otp_hash(otp)
    pending['otp_sent_count'] = pending.get('otp_sent_count', 0) + 1
    pending['otp_expires'] = time.time() + OTP_TTL_SECONDS
    request.session[SESSION_KEY] = pending
    request.session.modified = True

    send_signup_otp_email(pending['email'], otp)
    return True, ''


def remaining_otp_sends(request) -> int:
    pending = get_pending_signup(request)
    if not pending:
        return 0
    return max(0, MAX_OTP_SENDS - pending.get('otp_sent_count', 0))


def masked_pending_email(request) -> str:
    pending = get_pending_signup(request)
    if not pending:
        return ''
    return _mask_email(pending['email'])
