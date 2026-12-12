from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.periode_kepengurusan import periode_kepengurusan_repository as crud
from modules.periode_kepengurusan.periode_kepengurusan_model import (
    PeriodeKepengurusanResponse, 
    PeriodeKepengurusanCreate, 
    PeriodeKepengurusan, 
    PeriodeKepengurusanUpdate, 
    PeriodeKepengurusanResponses
)


router = APIRouter(prefix="/periode_kepengurusan", tags=["Periode Kepengurusan"])

@router.post(
    "/",
    operation_id="create_periode_kepengurusan",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=PeriodeKepengurusanResponse,
)
def create_periode_kepengurusan(session: SessionDep, data_in: PeriodeKepengurusanCreate) -> PeriodeKepengurusan:
    return crud.create(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_periode_kepengurusans",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=PeriodeKepengurusanResponses
)
def read_periode_kepengurusans(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_periode_kepengurusan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=PeriodeKepengurusanResponse
)
def read_periode_kepengurusan(session: SessionDep, id: int) -> PeriodeKepengurusanResponse:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_periode_kepengurusan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.UPDATE
    ))],
    response_model=PeriodeKepengurusanResponse,
)
def update_periode_kepengurusan(
    session: SessionDep, id: int, data_in: PeriodeKepengurusanUpdate
) -> PeriodeKepengurusan:
    return crud.update(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_periode_kepengurusan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.DELETE,
    ))],
)
def delete_periode_kepengurusan(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)
