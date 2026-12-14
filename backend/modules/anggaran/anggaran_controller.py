from typing import Any

from fastapi import APIRouter, Depends

from api.deps import CurrentUser, RequireManajemenAccess, SessionDep
from modules.anggaran import anggaran_repository as crud
from modules.anggaran.anggaran_model import (
    Anggaran,
    AnggaranCreate,
    AnggaranResponse,
    AnggaranResponses,
    AnggaranUpdate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.models import Message

router = APIRouter(prefix="/anggaran", tags=["Anggaran"])

@router.post(
    "/",
    operation_id="create_anggaran",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.CREATE))],
    response_model=AnggaranResponse,
)
def create_anggaran(
    session: SessionDep,
    data_in: AnggaranCreate,
) -> Anggaran:
    return crud.create_anggaran(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_anggarans",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.READ))],
    response_model=AnggaranResponses,
)
def read_anggarans(
    session: SessionDep,
    id_program_kerja: int | None = None,
) -> Any:
    return crud.read_anggarans(session=session, id_program_kerja=id_program_kerja)


@router.get(
    "/{id}",
    operation_id="read_anggaran",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.READ))],
    response_model=AnggaranResponse,
)
def read_anggaran(session: SessionDep, id: int) -> AnggaranResponse:
    return crud.read_anggaran(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_anggaran",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.UPDATE))],
    response_model=AnggaranResponse,
)
def update_anggaran(
    session: SessionDep,
    id: int,
    data_in: AnggaranUpdate,
    current_user: CurrentUser,
) -> Anggaran:
    from sqlmodel import select

    from modules.user_role.user_role_model import UserRole

    statement = select(UserRole).where(UserRole.id_user == current_user.id)
    user_role = session.exec(statement).first()
    role_name = user_role.roles.nama if user_role else None

    return crud.update_anggaran(session=session, id=id, data_in=data_in, updated_by_role=role_name)


@router.delete(
    "/{id}",
    operation_id="delete_anggaran",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_anggaran(session: SessionDep, id: int) -> Message:
    return crud.delete_anggaran(session=session, id=id)


