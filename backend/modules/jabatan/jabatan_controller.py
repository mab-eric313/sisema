from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.jabatan import jabatan_repository as crud
from modules.jabatan.jabatan_model import (
    JabatanResponse, 
    JabatanCreate, 
    Jabatan, 
    JabatanUpdate, 
    JabatanResponses
)


router = APIRouter(prefix="/jabatan", tags=["Jabatan"])

@router.post(
    "/",
    operation_id="create_jabatan",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=JabatanResponse,
)
def create_jabatan(session: SessionDep, data_in: JabatanCreate) -> Jabatan:
    return crud.create(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_jabatans",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=JabatanResponses
)
def read_jabatans(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_jabatan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=JabatanResponse
)
def read_jabatan(session: SessionDep, id: int) -> JabatanResponse:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_jabatan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.UPDATE
    ))],
    response_model=JabatanResponse,
)
def update_jabatan(
    session: SessionDep, id: int, data_in: JabatanUpdate
) -> Jabatan:
    return crud.update(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_jabatan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.DELETE,
    ))],
)
def delete_jabatan(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)
