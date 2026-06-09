
import os
import jwt
import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "homelease-super-secret-key-2024-secure")
security = HTTPBearer()


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_token(user_id: str, roles: list) -> str:
    payload = {
        "user_id": user_id,
        "roles": roles,
        "exp": datetime.now(timezone.utc) + timedelta(days=1),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        return jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")


optional_security = HTTPBearer(auto_error=False)


def get_optional_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        optional_security)) -> Optional[dict]:
    if not credentials:
        return None
    try:
        return jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=["HS256"])
    except Exception:
        return None


def require_roles(*roles):

    def check(user: dict = Depends(get_current_user)):
        for role in roles:
            if role in user.get("roles", []):
                return user
        raise HTTPException(403, "Access denied")
    return check
