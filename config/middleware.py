from django.conf import settings
from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin


class LoginRequiredMiddleware(MiddlewareMixin):
    """
    Login bo'lmagan user:
      - /accounts/* (login/reset/change) sahifalarga kira oladi
      - /admin/* sahifalarga kira oladi (u baribir o'zi login so'raydi)
      - qolgan hammasiga kira olmaydi -> login page
    """
    def process_request(self, request):
        if request.user.is_authenticated:
            return None

        path = request.path_info  # /something/

        # ruxsat etilgan prefixlar
        allowed_prefixes = ("/accounts/", "/admin/")

        if path.startswith(allowed_prefixes):
            return None

        # static/media (DEBUGda) ham ochiq bo'lsin
        if settings.DEBUG and (path.startswith("/static/") or path.startswith("/media/")):
            return None

        return redirect(settings.LOGIN_URL)
