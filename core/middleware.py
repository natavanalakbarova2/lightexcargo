import uuid


class SecurityHeadersMiddleware:
    """Adds conservative browser security headers without external dependencies."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(self), payment=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.setdefault("X-Permitted-Cross-Domain-Policies", "none")
        response.setdefault("Content-Security-Policy", "default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'self'; img-src 'self' data: https:; font-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self';")
        response.setdefault("X-Robots-Tag", "noindex, nofollow" if self._private_path(request.path) else "all")
        return response

    @staticmethod
    def _private_path(path: str) -> bool:
        normalized = path
        for prefix in ("/az/", "/ru/", "/en/"):
            if normalized.startswith(prefix):
                normalized = "/" + normalized[len(prefix):]
                break
        private_prefixes = ("/admin/", "/control/", "/accounts/", "/dashboard/", "/quote/success/", "/login/", "/register/", "/password-reset/", "/reset/")
        return normalized.startswith(private_prefixes)


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))[:64]
        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        return response
