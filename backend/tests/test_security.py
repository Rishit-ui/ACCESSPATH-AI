import os
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://invalid:invalid@localhost:5432/invalid")
os.environ.setdefault("JWT_SECRET", "test-only-secret-not-for-production")
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jwt import encode
from app.audit import redact_metadata
from app.config import Settings, get_settings
from app.models import UserRole
from app.routers.auth import logout
from app.security import create_access_token, get_current_user, hash_password, require_roles, verify_password


def test_password_hash_is_argon2_and_verifies():
    encoded = hash_password("correct horse battery staple")
    assert encoded.startswith("$argon2")
    assert verify_password("correct horse battery staple", encoded)
    assert not verify_password("incorrect", encoded)


def test_access_token_has_subject_and_expiration():
    token = create_access_token("user-id", 0)
    from jwt import decode
    claims = decode(token, get_settings().jwt_secret, algorithms=[get_settings().jwt_algorithm])
    assert claims["sub"] == "user-id"
    assert claims["ver"] == 0
    assert "exp" in claims


def _credentials(token: str):
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def _user(version=0, role=UserRole.CONTRIBUTOR):
    return SimpleNamespace(id="user-id", token_version=version, is_active=True, roles=[SimpleNamespace(role=role)])


def test_token_version_mismatch_and_logout_reuse_are_rejected():
    user, db = _user(), SimpleNamespace(get=lambda *_: user, add=lambda *_: None, commit=lambda: None)
    token = create_access_token("user-id", 0)
    assert get_current_user(_credentials(token), db) is user
    logout(user, db)
    with pytest.raises(HTTPException) as error:
        get_current_user(_credentials(token), db)
    assert error.value.status_code == 401


@pytest.mark.parametrize("token", ["not-a-jwt", "abc.def.ghi"])
def test_invalid_token_formats_are_rejected(token):
    with pytest.raises(HTTPException) as error:
        get_current_user(_credentials(token), SimpleNamespace(get=lambda *_: None))
    assert error.value.status_code == 401


def test_expired_and_tampered_tokens_are_rejected():
    settings, user = get_settings(), _user()
    expired = encode({"sub": "user-id", "ver": 0, "exp": datetime.now(timezone.utc) - timedelta(seconds=1)}, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    valid = create_access_token("user-id", 0)
    header, payload, signature = valid.split(".")
    tampered = ".".join((header, payload, ("a" if signature[0] != "a" else "b") + signature[1:]))
    for token in (expired, tampered):
        with pytest.raises(HTTPException) as error:
            get_current_user(_credentials(token), SimpleNamespace(get=lambda *_: user))
        assert error.value.status_code == 401


def test_role_authorization_and_registration_role_boundary():
    contributor = _user(role=UserRole.CONTRIBUTOR)
    with pytest.raises(HTTPException) as error:
        require_roles(UserRole.SYSTEM_ADMIN)(contributor)
    assert error.value.status_code == 403
    from app.schemas import RegisterRequest
    assert "role" not in RegisterRequest.model_fields


def test_production_secret_and_cors_validation():
    with pytest.raises(ValueError):
        Settings(app_env="production", database_url="postgresql://example", jwt_secret="replace-with-a-long-random-secret", cors_origins="*")
    settings = Settings(app_env="production", database_url="postgresql://example", jwt_secret="a" * 32, cors_origins="https://app.example", rate_limit_store="redis", rate_limit_redis_url="redis://localhost:6379/0")
    assert settings.jwt_secret == "a" * 32


def test_audit_redaction_never_retains_credentials():
    redacted = redact_metadata({"password": "pw", "access_token": "jwt", "email": "person@example.com"})
    assert redacted == {"password": "[REDACTED]", "access_token": "[REDACTED]", "email": "person@example.com"}
