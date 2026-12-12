from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from api.deps import RequireManajemenAccess, SessionDep, CurrentUser
from modules.keuangan import keuangan_repository as crud
from modules.keuangan.keuangan_model import (
    Anggaran,
    AnggaranCreate,
    AnggaranUpdate,
    AnggaranResponse,
    AnggaranResponses,
    AnggaranDetail,
    AnggaranDetailCreate,
    AnggaranDetailUpdate,
    AnggaranDetailResponse,
    AnggaranDetailResponses,
    TransaksiKeuangan,
    TransaksiKeuanganCreate,
    TransaksiKeuanganUpdate,
    TransaksiKeuanganResponse,
    TransaksiKeuanganResponses,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
    ManajemenRBACEnum as mre,
)
from modules.models import Message


router = APIRouter(prefix="/anggaran", tags=["Keuangan"])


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
    from modules.user_role.user_role_model import UserRole
    from sqlmodel import select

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


# --- Detail Anggaran ---


@router.post(
    "/{anggaran_id}/detail",
    operation_id="create_anggaran_detail",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.CREATE))],
    response_model=AnggaranDetailResponse,
)
def create_anggaran_detail(
    session: SessionDep,
    anggaran_id: int,
    data_in: AnggaranDetailCreate,
) -> AnggaranDetail:
    return crud.create_anggaran_detail(session=session, anggaran_id=anggaran_id, data_in=data_in)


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
    return crud.read_anggaran_details(session=session, anggaran_id=anggaran_id, skip=skip, limit=limit)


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
    return crud.update_anggaran_detail(session=session, anggaran_id=anggaran_id, id=id, data_in=data_in)


@router.delete(
    "/{anggaran_id}/detail/{id}",
    operation_id="delete_anggaran_detail",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.KEUANGAN, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_anggaran_detail(
    session: SessionDep,
    anggaran_id: int,
    id: int,
) -> Message:
    return crud.delete_anggaran_detail(session=session, anggaran_id=anggaran_id, id=id)


# --- Transaksi Keuangan ---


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
