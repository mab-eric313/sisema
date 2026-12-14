
from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.anggaran_detail import anggaran_detail_repository as crud
from modules.anggaran_detail.anggaran_detail_model import (
    AnggaranDetail,
    AnggaranDetailCreate,
    AnggaranDetailResponse,
    AnggaranDetailResponses,
    AnggaranDetailUpdate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.models import Message

router = APIRouter(prefix="/anggaran-detail", tags=["Anggaran Detail"])


@router.post(
    "/{anggaran_id}/detail",
    operation_id="create_anggaran_detail",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.CREATE))],
    response_model=AnggaranDetailResponse,
)
def create_anggaran_detail(
    session: SessionDep, anggaran_id: int, data_in: AnggaranDetailCreate
) -> AnggaranDetail:
    return crud.create_anggaran_detail(
        session=session, anggaran_id=anggaran_id, data_in=data_in
    )


@router.get(
    "/{anggaran_id}/detail",
    operation_id="read_anggaran_details",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.READ))],
    response_model=AnggaranDetailResponses,
)
def read_anggaran_details(
    session: SessionDep,
    anggaran_id: int,
    skip: int = 0,
    limit: int = 200,
) -> AnggaranDetailResponses:
    return crud.read_anggaran_details(
        session=session, anggaran_id=anggaran_id, skip=skip, limit=limit
    )


@router.patch(
    "/{anggaran_id}/detail/{id}",
    operation_id="update_anggaran_detail",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.UPDATE))],
    response_model=AnggaranDetailResponse,
)
def update_anggaran_detail(
    session: SessionDep,
    anggaran_id: int,
    id: int,
    data_in: AnggaranDetailUpdate,
) -> AnggaranDetail:
    return crud.update_anggaran_detail(
        session=session, anggaran_id=anggaran_id, id=id, data_in=data_in
    )


@router.delete(
    "/{anggaran_id}/detail/{id}",
    operation_id="delete_anggaran_detail",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_anggaran_detail(session: SessionDep, anggaran_id: int, id: int) -> Message:
    return crud.delete_anggaran_detail(
        session=session, anggaran_id=anggaran_id, id=id
    )
