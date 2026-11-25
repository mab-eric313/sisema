from modules.models import Message
import uuid
from sqlmodel import func, select, Session
from typing import Any
from modules.user_role.user_role_model import UserRoleResponse, UserRole, UserRolesResponse, UserRoleCreate, UserRoleUpdate
from modules.user_role import user_role_repository as crud
from api.deps import allow_account_rbac, SessionDep, allow_admin
from fastapi import APIRouter, Depends


router = APIRouter(prefix="/user-role", tags=["User Role"])

@router.post(
    "/",
    operation_id="create_user_role",
    dependencies=[Depends(allow_admin)],
    response_model=UserRole
)
def create_user_role(session: SessionDep, user_role_in: UserRoleCreate) -> UserRole:
    return crud.create(session=session, user_role_in=user_role_in)


@router.get(
    "/",
    operation_id="read_user_roles",
    dependencies=[Depends(allow_account_rbac)],
    response_model=UserRolesResponse,
)
def read_user_roles(session: SessionDep) -> Any:
    """
    Retrieve user roles
    """
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_user_role",
    dependencies=[Depends(allow_account_rbac)],
    response_model=UserRoleResponse,
)
def read_user_role(session: SessionDep, id: uuid.UUID) -> Any:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_user_role",
    dependencies=[Depends(allow_admin)],
    response_model=UserRoleResponse,
)
def update_user_role(
    session: SessionDep, id: uuid.UUID, db_user_role: UserRole
) -> UserRole:
    return crud.update(session=session, id=id, db_user_role=db_user_role)


@router.delete(
    "/{id}",
    operation_id="delete_user_role",
    dependencies=[Depends(allow_admin)],
)
def delete_user_role(*, session: SessionDep, id: uuid.UUID) -> Message:
    return crud.delete(session=session, id=id)
