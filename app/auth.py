import os
from itsdangerous import URLSafeTimedSerializer
from fastapi import Request, HTTPException
from fastapi.responses import RedirectResponse

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

serializer = URLSafeTimedSerializer(SECRET_KEY)
COOKIE_NAME = "admin_session"
MAX_AGE = 24 * 60 * 60  # 24 hours


def create_session_token() -> str:
    return serializer.dumps({"authenticated": True})


def verify_session_token(token: str) -> bool:
    try:
        data = serializer.loads(token, max_age=MAX_AGE)
        return data.get("authenticated", False)
    except Exception:
        return False


def verify_password(password: str) -> bool:
    return password == ADMIN_PASSWORD


def get_current_admin(request: Request) -> bool:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return False
    return verify_session_token(token)


def require_admin(request: Request):
    if not get_current_admin(request):
        raise HTTPException(status_code=303, headers={"Location": "/admin/login"})
