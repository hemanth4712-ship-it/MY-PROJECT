from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session, joinedload

from app.core.audit import write_audit_log
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from app.models.user import Role, User
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UpdateUserRoleRequest,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role.name if user.role else "viewer",
        is_active=user.is_active,
        created_at=user.created_at,
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = (
        db.query(User)
        .options(joinedload(User.role))
        .filter(User.email == payload.email.lower().strip())
        .first()
    )
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    role_name = user.role.name if user.role else "viewer"
    token = create_access_token(user.id, user.email, role_name)
    write_audit_log(
        db,
        action="USER_LOGIN",
        resource_type="user",
        resource_id=str(user.id),
        user=user,
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    return TokenResponse(access_token=token, user=_to_user_out(user))


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = payload.email.lower().strip()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    viewer_role = db.query(Role).filter(Role.name == "viewer").first()
    if not viewer_role:
        viewer_role = Role(name="viewer", description="Read-only observer")
        db.add(viewer_role)
        db.flush()

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        role_id=viewer_role.id,
        is_active=True,
    )
    db.add(user)
    db.flush()
    write_audit_log(db, action="USER_REGISTER", resource_type="user", resource_id=str(user.id), user=user)
    db.commit()
    db.refresh(user)
    user_loaded = db.query(User).options(joinedload(User.role)).filter(User.id == user.id).first()
    token = create_access_token(user.id, user.email, "viewer")
    return TokenResponse(access_token=token, user=_to_user_out(user_loaded))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return _to_user_out(current_user)


@router.get("/users", response_model=list[UserOut])
def list_users(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> list[UserOut]:
    users = db.query(User).options(joinedload(User.role)).order_by(User.id.asc()).all()
    return [_to_user_out(u) for u in users]


@router.patch("/users/{user_id}/role", response_model=UserOut)
def update_user_role(
    user_id: int,
    payload: UpdateUserRoleRequest,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> UserOut:
    user = db.query(User).options(joinedload(User.role)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    role = db.query(Role).filter(Role.name == payload.role).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role")
    user.role_id = role.id
    if payload.is_active is not None:
        user.is_active = payload.is_active
    write_audit_log(
        db,
        action="UPDATE_USER_ROLE",
        resource_type="user",
        resource_id=str(user.id),
        user=admin,
        details={"new_role": payload.role, "is_active": user.is_active},
    )
    db.commit()
    db.refresh(user)
    user_loaded = db.query(User).options(joinedload(User.role)).filter(User.id == user.id).first()
    return _to_user_out(user_loaded)
