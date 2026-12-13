from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.aspirasi_tindak_lanjut import (
    aspirasi_tindak_lanjut_repository as crud,
)
from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import (
    AspirasiTindakLanjut,
    AspirasiTindakLanjutCreate,
    AspirasiTindakLanjutResponse,
    AspirasiTindakLanjutResponses,
    AspirasiTindakLanjutUpdate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
    PermissionEnum as pe,
)
from modules.models import Message

router = APIRouter(prefix="/aspirasi/{aspirasi_id}/tindak-lanjut", tags=["Aspirasi Tindak Lanjut"])


@router.post(
    "/",
    operation_id="create_aspirasi_tindak_lanjut",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.CREATE))],
    response_model=AspirasiTindakLanjutResponse,
)
def create_tindak_lanjut(
    session: SessionDep,
    aspirasi_id: int,
    data_in: AspirasiTindakLanjutCreate,
) -> AspirasiTindakLanjut:
    return crud.create_tindak_lanjut(
        session=session, aspirasi_id=aspirasi_id, data_in=data_in
    )


@router.get(
    "/",
    operation_id="read_aspirasi_tindak_lanjuts",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.READ))],
    response_model=AspirasiTindakLanjutResponses,
)
def read_tindak_lanjuts(
    session: SessionDep,
    aspirasi_id: int,
    skip: int = 0,
    limit: int = 200,
) -> AspirasiTindakLanjutResponses:
    return crud.read_tindak_lanjuts(
        session=session, aspirasi_id=aspirasi_id, skip=skip, limit=limit
    )


@router.get(
    "/{id}",
    operation_id="read_aspirasi_tindak_lanjut",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.READ))],
    response_model=AspirasiTindakLanjutResponse,
)
def read_tindak_lanjut(
    session: SessionDep, aspirasi_id: int, id: int
) -> AspirasiTindakLanjutResponse:
    return crud.read_tindak_lanjut(session=session, aspirasi_id=aspirasi_id, id=id)


@router.patch(
    "/{id}",
    operation_id="update_aspirasi_tindak_lanjut",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.UPDATE))],
    response_model=AspirasiTindakLanjutResponse,
)
def update_tindak_lanjut(
    session: SessionDep,
    aspirasi_id: int,
    id: int,
    data_in: AspirasiTindakLanjutUpdate,
) -> AspirasiTindakLanjut:
    return crud.update_tindak_lanjut(
        session=session, aspirasi_id=aspirasi_id, id=id, data_in=data_in
    )


@router.delete(
    "/{id}",
    operation_id="delete_aspirasi_tindak_lanjut",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_tindak_lanjut(session: SessionDep, aspirasi_id: int, id: int) -> Message:
    return crud.delete_tindak_lanjut(
        session=session, aspirasi_id=aspirasi_id, id=id
    )
