"""
Auth middleware: require login + enforce 5-hour session limit.
"""
import time

from django.conf import settings
from django.contrib.auth import logout
from django.shortcuts import redirect

SESSION_MAX_AGE = 5 * 60 * 60  # 5 hours


class LoginRequiredMiddleware:
    """Redirect guests to login; log out when session is older than 5 hours."""

    EXEMPT_PREFIXES = (
        '/login/',
        '/logout/',
        '/accounts/login/',
        '/accounts/logout/',
        '/accounts/register/',
        '/accounts/register/verify-otp/',
        '/accounts/teacher/register/',
        '/accounts/admin/login/',
        '/accounts/teacher/login/',
        '/accounts/password-reset',
        '/static/',
        '/media/',
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def _is_exempt(self, path: str) -> bool:
        if path.startswith('/admin/'):
            return True
        return any(path.startswith(prefix) for prefix in self.EXEMPT_PREFIXES)

    def __call__(self, request):
        path = request.path

        if request.user.is_authenticated:
            login_time = request.session.get('_auth_login_time')
            if not login_time or (time.time() - float(login_time)) > SESSION_MAX_AGE:
                logout(request)
                request.session.flush()
                return redirect(f'{settings.LOGIN_URL}?expired=1')
            return self.get_response(request)

        if self._is_exempt(path):
            return self.get_response(request)

        return redirect(f'{settings.LOGIN_URL}?next={request.get_full_path()}')
