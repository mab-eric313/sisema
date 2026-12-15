from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.pengawasan_temuan import pengawasan_temuan_repository as crud
from modules.pengawasan_temuan.pengawasan_temuan_model import (
    PengawasanTemuanResponse, 
    PengawasanTemuanCreate, 
    PengawasanTemuan, 
    PengawasanTemuanUpdate, 
    PengawasanTemuanResponses
)


router = APIRouter(prefix="/pengawasan-temuan", tags=["Pengawasan Temuan"])

@router.post(
    "/",
    operation_id="create_pengawasan_temuan",
    dependencies=[
        Depends(RequireManajemenAccess(
            nama_manajemen=mre.PENGAWASAN, crud_action=pe.CREATE)
        )
    ],
    response_model=PengawasanTemuanResponse,
)
def create_pengawasan_temuan(
    session: SessionDep, 
    data_in: PengawasanTemuanCreate
) -> PengawasanTemuan:
    return crud.create(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_pengawasan_temuans",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.READ
    ))],
    response_model=PengawasanTemuanResponses
)
def read_pengawasan_temuans(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_pengawasan_temuan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.READ
    ))],
    response_model=PengawasanTemuanResponse
)
def read_pengawasan_temuan(
    session: SessionDep, 
    id: int
) -> PengawasanTemuanResponse:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_pengawasan_temuan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.UPDATE
    ))],
    response_model=PengawasanTemuanResponse,
)
def update_pengawasan_temuan(
    session: SessionDep, id: int, data_in: PengawasanTemuanUpdate
) -> PengawasanTemuan:
    return crud.update(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_pengawasan_temuan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.DELETE,
    ))],
)
def delete_pengawasan_temuan(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)



