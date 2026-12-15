from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.pengawasan import pengawasan_repository as crud
from modules.pengawasan.pengawasan_model import (
    Pengawasan, 
    PengawasanCreate, 
    PengawasanDetail, 
    PengawasanResponse, 
    PengawasanResponses,
    PengawasanUpdate,
)


router = APIRouter(prefix="/pengawasan", tags=["Pengawasan"])

@router.post(
    "/",
    operation_id="create_pengawasan",
    dependencies=[
        Depends(RequireManajemenAccess(
            nama_manajemen=mre.PENGAWASAN, crud_action=pe.CREATE)
        )
    ],
    response_model=PengawasanDetail,
)
def create_pengawasan(session: SessionDep, data_in: PengawasanCreate) -> PengawasanDetail:
    return crud.create_with_relations(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_pengawasans",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.READ
    ))],
    response_model=PengawasanResponses
)
def read_pengawasans(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_pengawasan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.READ
    ))],
    response_model=PengawasanDetail
)
def read_pengawasan(session: SessionDep, id: int) -> PengawasanResponse:
    return crud.read_one_with_relations(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_pengawasan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.UPDATE
    ))],
    response_model=PengawasanDetail,
)
def update_pengawasan(
    session: SessionDep, id: int, data_in: PengawasanUpdate
) -> PengawasanDetail:
    return crud.update_with_relations(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_pengawasan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PENGAWASAN, crud_action=pe.DELETE,
    ))],
)
def delete_pengawasan(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)


