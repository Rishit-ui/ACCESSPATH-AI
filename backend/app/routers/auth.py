from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import AuditLog, User, UserRole, UserRoleAssignment
from app.schemas import CurrentUserResponse, LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.security import create_access_token, get_current_user, hash_password, verify_password
from app.audit import redact_metadata
from app.config import get_settings
from app.rate_limit import LoginRateLimiter, client_ip, get_limiter

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> User:
    user = User(email=str(payload.email).lower(), password_hash=hash_password(payload.password))
    user.roles.append(UserRoleAssignment(role=UserRole.CONTRIBUTOR))
    db.add(user)
    try:
        db.flush()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.") from error
    db.add(AuditLog(actor_id=user.id, action="USER_REGISTERED", entity_type="user", entity_id=str(user.id), metadata_json=redact_metadata({"email": user.email})))
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db), limiter: LoginRateLimiter = Depends(get_limiter)) -> TokenResponse:
    limiter.check_ip(client_ip(request, get_settings()))
    limiter.check_account(str(payload.email))
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        limiter.record_failure(str(payload.email))
        if user:
            db.add(AuditLog(actor_id=user.id, action="LOGIN_FAILED", entity_type="user", entity_id=str(user.id)))
            db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.", headers={"WWW-Authenticate": "Bearer"})
    limiter.clear_failures(str(payload.email))
    db.add(AuditLog(actor_id=user.id, action="LOGIN_SUCCEEDED", entity_type="user", entity_id=str(user.id)))
    db.commit()
    return TokenResponse(access_token=create_access_token(str(user.id), user.token_version))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> None:
    user.token_version += 1
    db.add(AuditLog(actor_id=user.id, action="LOGOUT", entity_type="user", entity_id=str(user.id)))
    db.commit()


@router.get("/me", response_model=CurrentUserResponse)
def me(user: User = Depends(get_current_user)) -> CurrentUserResponse:
    return CurrentUserResponse(id=user.id, email=user.email, created_at=user.created_at, roles=sorted(role.role.value for role in user.roles))
