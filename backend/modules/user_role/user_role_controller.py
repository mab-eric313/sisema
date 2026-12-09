import uuid
from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import ManajemenRBACEnum as mre
from modules.manajemen_rbac.manajemen_rbac_model import PermissionEnum as pe
from modules.models import Message
from modules.user_role import user_role_repository as crud
from modules.user_role.user_role_model import (
    UserRole,
    UserRoleCreate,
    UserRoleResponse,
    UserRoleUpdate,
    UserRolesResponse,
)

router = APIRouter(prefix="/user-role", tags=["User Role"])


@router.post(
    "/",
    operation_id="create_user_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=UserRole,
)
def create_user_role(session: SessionDep, user_role_in: UserRoleCreate) -> UserRole:
    return crud.create(session=session, user_role_in=user_role_in)


@router.get(
    "/",
    operation_id="read_user_roles",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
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
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=UserRoleResponse,
)
def read_user_role(session: SessionDep, id: uuid.UUID) -> Any:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_user_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.UPDATE))
    ],
    response_model=UserRoleResponse,
)
def update_user_role(
    session: SessionDep, id: uuid.UUID, db_user_role: UserRoleUpdate
) -> UserRole:
    return crud.update(session=session, id=id, user_role_in=db_user_role)


@router.delete(
    "/{id}",
    operation_id="delete_user_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.DELETE))
    ],
)
def delete_user_role(*, session: SessionDep, id: uuid.UUID) -> Message:
    return crud.delete(session=session, id=id)
