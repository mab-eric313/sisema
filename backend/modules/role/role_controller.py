from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBAC,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.models import Message
from modules.role import role_repository as crud
from modules.role.role_model import (
    Role,
    RoleCreate,
    RoleResponse,
    RolesResponse,
    RoleUpdate,
)
from modules.user_role.user_role_model import UserRole

router = APIRouter(prefix="/role", tags=["Role"])


@router.get(
    "/",
    operation_id="read_roles",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=RolesResponse,
)
def read_roles(session: SessionDep, skip: int = 0, limit: int = 100) -> RolesResponse:
    """
    Retrieve roles
    """
    return crud.read_all(session=session, skip=skip, limit=limit)


@router.get(
    "/{id}",
    operation_id="read_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=RoleResponse,
)
def read_role(session: SessionDep, id: int) -> Role:
    """
    Get role by id
    """
    role = crud.read_one(session=session, id=id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@router.post(
    "/",
    operation_id="create_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=RoleResponse,
)
def create_role(session: SessionDep, role_in: RoleCreate) -> Role:
    """
    Create new role
    """
    cleaned_name = role_in.nama.strip()
    if not cleaned_name:
        raise HTTPException(status_code=400, detail="Role name cannot be empty")
    existing = crud.get_by_nama(session=session, nama=cleaned_name)
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Role with this name already exists",
        )
    return crud.create(
        session=session,
        role_create=RoleCreate(nama=cleaned_name, is_unique=role_in.is_unique),
    )


@router.patch(
    "/{id}",
    operation_id="update_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.UPDATE))
    ],
    response_model=RoleResponse,
)
def update_role(session: SessionDep, id: int, role_in: RoleUpdate) -> Role:
    """
    Update a role
    """
    role = crud.read_one(session=session, id=id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if role_in.nama is not None:
        cleaned_name = role_in.nama.strip()
        if not cleaned_name:
            raise HTTPException(status_code=400, detail="Role name cannot be empty")
        existing = crud.get_by_nama(session=session, nama=cleaned_name)
        if existing and existing.id != role.id:
            raise HTTPException(
                status_code=409,
                detail="Role with this name already exists",
            )
        role_in = RoleUpdate(nama=cleaned_name, is_unique=role_in.is_unique)

    return crud.update(session=session, db_role=role, role_update=role_in)


@router.delete(
    "/{id}",
    operation_id="delete_role",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.DELETE))
    ],
)
def delete_role(session: SessionDep, id: int) -> Message:
    """
    Delete a role
    """
    role = crud.read_one(session=session, id=id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    has_user = session.exec(select(UserRole).where(UserRole.id_role == id)).first()
    if has_user:
        raise HTTPException(
            status_code=409,
            detail="Role is currently assigned to one or more users",
        )

    has_rbac = session.exec(
        select(ManajemenRBAC).where(ManajemenRBAC.id_role == id)
    ).first()
    if has_rbac:
        raise HTTPException(
            status_code=409,
            detail="Role still has RBAC permissions configured. Delete those rules first",
        )

    return crud.delete(session=session, role=role)
