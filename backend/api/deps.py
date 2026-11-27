from collections.abc import Generator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlmodel import Session, select

from core.config import settings
from core.db import engine
from modules.auth import auth_service as security
from modules.auth.auth_model import TokenPayload
from modules.user.user_model import User
from modules.role.role_model import RoleEnum, Role
from modules.role import role_repository as role_crud
from modules.user_role.user_role_model import UserRole
from modules.manajemen_rbac.manajemen_rbac_model import ManajemenRBAC, PermissionEnum
from modules.manajemen_rbac import manajemen_rbac_repository as manajemen_rbac_crud

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login/access-token"
)

class RequireManajemenAccess:
    def __init__(self, nama_manajemen: str, crud_action: str):
        self.nama_manajemen = nama_manajemen
        self.crud_action = crud_action

    def __call__(self, session: SessionDep, user_role: UserRoleDep):
        statement = select(ManajemenRBAC).where(
            ManajemenRBAC.id_role == user_role.id_role,
            ManajemenRBAC.nama == self.nama_manajemen,
        )
        manajemen_rbac = session.exec(statement).first()
        if not manajemen_rbac or self.crud_action not in manajemen_rbac.permission:
            raise HTTPException(
                status_code=403, detail="You don't have enough permission"
            )
        return manajemen_rbac


def get_db() -> Generator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[str, Depends(reusable_oauth2)]


def get_current_user(session: SessionDep, token: TokenDep) -> User:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except InvalidTokenError, ValidationError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    user = session.get(User, token_data.sub)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user


def get_current_user_role(
    session: SessionDep, current_user: CurrentUser
) -> UserRole:
    statement = select(UserRole).where(UserRole.id_user == current_user.id)
    user_role = session.exec(statement).first()
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")
    return user_role


CurrentUser = Annotated[User, Depends(get_current_user)]
UserRoleDep = Annotated[UserRole, Depends(get_current_user_role)]


def get_current_active_superuser(current_user: CurrentUser) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="The user doesn't have enough privileges"
        )
    return current_user
