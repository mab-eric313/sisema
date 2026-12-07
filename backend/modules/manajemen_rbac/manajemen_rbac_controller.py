from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select

from api.deps import CurrentUser, RequireManajemenAccess, SessionDep
from modules.manajemen_rbac import manajemen_rbac_repository as crud
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACCreate,
    ManajemenRBACResponse,
    ManajemenRBACResponses,
    ManajemenRBACUpdate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.models import Message
from modules.role import role_repository as role_crud
from modules.user_role.user_role_model import UserRole

router = APIRouter(prefix="/manajemen-rbac", tags=["Manajemen RBAC"])


@router.get(
    "/",
    operation_id="read_manajemen_rbacs",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=ManajemenRBACResponses,
)
def read_manajemen_rbacs(
    session: SessionDep,
    id_role: int | None = None,
    nama: mre | None = None,
    skip: int = 0,
    limit: int = 200,
) -> ManajemenRBACResponses:
    """
    Retrieve RBAC rules
    """
    return crud.read_all(
        session=session,
        id_role=id_role,
        nama=nama.value if nama else None,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/me",
    operation_id="read_my_manajemen_rbacs",
    response_model=ManajemenRBACResponses,
)
def read_my_manajemen_rbacs(
    session: SessionDep,
    current_user: CurrentUser,
) -> ManajemenRBACResponses:
    """
    Retrieve RBAC permissions for the current authenticated user's role
    """
    user_role = session.exec(
        select(UserRole).where(UserRole.id_user == current_user.id)
    ).first()
    if not user_role:
        return ManajemenRBACResponses(data=[], count=0)

    return crud.read_all(session=session, id_role=user_role.id_role)


@router.get(
    "/{id}",
    operation_id="read_manajemen_rbac",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.READ))
    ],
    response_model=ManajemenRBACResponse,
)
def read_manajemen_rbac(session: SessionDep, id: int) -> ManajemenRBACResponse:
    """
    Get RBAC rule by id
    """
    item = crud.read_one(session=session, id=id)
    if not item:
        raise HTTPException(status_code=404, detail="ManajemenRBAC not found")
    return crud.to_response(item)


@router.post(
    "/",
    operation_id="create_manajemen_rbac",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=ManajemenRBACResponse,
)
def create_manajemen_rbac(
    session: SessionDep, manajemen_rbac_in: ManajemenRBACCreate
) -> ManajemenRBACResponse:
    """
    Create new RBAC rule
    """
    role = role_crud.read_one(session=session, id=manajemen_rbac_in.id_role)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    existing = crud.get_by_role_and_nama(
        session=session,
        id_role=manajemen_rbac_in.id_role,
        nama=manajemen_rbac_in.nama.value,
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="RBAC rule for this role and module already exists",
        )

    created = crud.create(session=session, manajemen_rbac_create=manajemen_rbac_in)
    return crud.to_response(created)


@router.patch(
    "/{id}",
    operation_id="update_manajemen_rbac",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.UPDATE))
    ],
    response_model=ManajemenRBACResponse,
)
def update_manajemen_rbac(
    session: SessionDep, id: int, manajemen_rbac_in: ManajemenRBACUpdate
) -> ManajemenRBACResponse:
    """
    Update an RBAC rule
    """
    item = crud.read_one(session=session, id=id)
    if not item:
        raise HTTPException(status_code=404, detail="ManajemenRBAC not found")

    target_id_role = (
        manajemen_rbac_in.id_role
        if manajemen_rbac_in.id_role is not None
        else item.id_role
    )
    target_nama = (
        manajemen_rbac_in.nama.value
        if manajemen_rbac_in.nama is not None
        else item.nama
    )

    if manajemen_rbac_in.id_role is not None:
        role = role_crud.read_one(session=session, id=manajemen_rbac_in.id_role)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")

    existing = crud.get_by_role_and_nama(
        session=session, id_role=target_id_role, nama=target_nama
    )
    if existing and existing.id != item.id:
        raise HTTPException(
            status_code=409,
            detail="RBAC rule for this role and module already exists",
        )

    updated = crud.update(
        session=session,
        db_manajemen_rbac=item,
        manajemen_rbac_update=manajemen_rbac_in,
    )
    return crud.to_response(updated)


@router.delete(
    "/{id}",
    operation_id="delete_manajemen_rbac",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.DELETE))
    ],
)
def delete_manajemen_rbac(session: SessionDep, id: int) -> Message:
    """
    Delete an RBAC rule
    """
    item = crud.read_one(session=session, id=id)
    if not item:
        raise HTTPException(status_code=404, detail="ManajemenRBAC not found")
    return crud.delete(session=session, manajemen_rbac=item)
