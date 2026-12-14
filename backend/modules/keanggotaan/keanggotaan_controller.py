from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.keanggotaan import keanggotaan_repository as crud
from modules.keanggotaan.keanggotaan_model import (
    KeanggotaanResponse, 
    KeanggotaanCreate, 
    Keanggotaan, 
    KeanggotaanUpdate, 
    KeanggotaanResponses, KeanggotaanDetail
)


router = APIRouter(prefix="/keanggotaan", tags=["Keanggotaan"])

@router.post(
    "/",
    operation_id="create_keanggotaan",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=KeanggotaanDetail,
)
def create_keanggotaan(
    session: SessionDep, data_in: KeanggotaanCreate
) -> KeanggotaanDetail:
    return crud.create_with_relations(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_keanggotaans",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=KeanggotaanResponses
)
def read_keanggotaans(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_keanggotaan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=KeanggotaanDetail
)
def read_keanggotaan(session: SessionDep, id: int) -> KeanggotaanDetail:
    return crud.read_one_with_relations(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_keanggotaan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.UPDATE
    ))],
    response_model=KeanggotaanDetail,
)
def update_keanggotaan(
    session: SessionDep, id: int, data_in: KeanggotaanUpdate
) -> KeanggotaanDetail:
    return crud.update_with_relations(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_keanggotaan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.DELETE,
    ))],
)
def delete_keanggotaan(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)



