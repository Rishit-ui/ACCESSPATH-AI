from datetime import datetime, timedelta, timezone
from jwt import ExpiredSignatureError, InvalidTokenError, decode, encode
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from app.config import get_settings
from app.database import get_db
from app.models import User, UserRole

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, encoded: str) -> bool:
    return password_hash.verify(password, encoded)


bearer_scheme = HTTPBearer(auto_error=False)


def create_access_token(subject: str, token_version: int) -> str:
    settings = get_settings()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    return encode({"sub": subject, "ver": token_version, "exp": expires_at}, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication is required.", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = decode(credentials.credentials, get_settings().jwt_secret, algorithms=[get_settings().jwt_algorithm])
        user = db.get(User, claims.get("sub"))
        if not user or not user.is_active or claims.get("ver") != user.token_version:
            raise ValueError("Invalid token subject or version")
        return user
    except (ExpiredSignatureError, InvalidTokenError, ValueError, TypeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token.", headers={"WWW-Authenticate": "Bearer"})


def require_roles(*allowed: UserRole):
    def dependency(user: User = Depends(get_current_user)) -> User:
        roles = {assignment.role for assignment in user.roles}
        if not roles.intersection(allowed):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions.")
        return user
    return dependency
