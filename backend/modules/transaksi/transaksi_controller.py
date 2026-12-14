from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.transaksi import transaksi_repository as crud
from modules.transaksi.transaksi_model import (
    TransaksiKeuangan,
    TransaksiKeuanganCreate,
    TransaksiKeuanganResponse,
    TransaksiKeuanganResponses,
    TransaksiKeuanganUpdate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
)
from modules.models import Message

router = APIRouter(prefix="/transaksi", tags=["Transaksi Keuangan"])

@router.post(
    "/{anggaran_id}/transaksi",
    operation_id="create_transaksi_keuangan",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.CREATE))],
    response_model=TransaksiKeuanganResponse,
)
def create_transaksi(
    session: SessionDep,
    anggaran_id: int,
    data_in: TransaksiKeuanganCreate,
) -> TransaksiKeuangan:
    return crud.create_transaksi(session=session, anggaran_id=anggaran_id, data_in=data_in)


@router.get(
    "/{anggaran_id}/transaksi",
    operation_id="read_transaksi_anggaran",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.READ))],
    response_model=TransaksiKeuanganResponses,
)
def read_transaksi(
    session: SessionDep,
    anggaran_id: int,
    jenis: str | None = None,
) -> Any:
    return crud.read_transaksi(session=session, anggaran_id=anggaran_id, jenis=jenis)


@router.patch(
    "/{anggaran_id}/transaksi/{id}",
    operation_id="update_transaksi_keuangan",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.UPDATE))],
    response_model=TransaksiKeuanganResponse,
)
def update_transaksi(
    session: SessionDep,
    anggaran_id: int,
    id: int,
    data_in: TransaksiKeuanganUpdate,
) -> TransaksiKeuangan:
    return crud.update_transaksi(session=session, anggaran_id=anggaran_id, id=id, data_in=data_in)


@router.delete(
    "/{anggaran_id}/transaksi/{id}",
    operation_id="delete_transaksi_keuangan",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_transaksi(
    session: SessionDep,
    anggaran_id: int,
    id: int,
) -> Message:
    return crud.delete_transaksi(session=session, anggaran_id=anggaran_id, id=id)
