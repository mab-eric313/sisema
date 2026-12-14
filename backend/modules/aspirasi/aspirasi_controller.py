from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.aspirasi import aspirasi_repository as crud
from modules.aspirasi.aspirasi_model import (
    Aspirasi,
    AspirasiCreate,
    AspirasiResponse,
    AspirasiResponses,
    AspirasiUpdate,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    ManajemenRBACEnum as mre,
    PermissionEnum as pe,
)
from modules.models import Message

router = APIRouter(prefix="/aspirasi", tags=["Aspirasi"])


@router.post(
    "/",
    operation_id="create_aspirasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.CREATE))],
    response_model=AspirasiResponse,
)
def create_aspirasi(session: SessionDep, data_in: AspirasiCreate) -> AspirasiResponse:
    return crud.create_aspirasi(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_aspirasies",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.READ))],
    response_model=AspirasiResponses,
)
def read_aspirasies(
    session: SessionDep,
    skip: int = 0,
    limit: int = 200,
    status: str | None = None,
    kategori: str | None = None,
) -> Any:
    return crud.read_aspirasies(
        session=session, skip=skip, limit=limit, status=status, kategori=kategori
    )


@router.get(
    "/{id}",
    operation_id="read_aspirasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.READ))],
    response_model=AspirasiResponse,
)
def read_aspirasi(session: SessionDep, id: int) -> AspirasiResponse:
    return crud.read_aspirasi(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_aspirasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.UPDATE))],
    response_model=AspirasiResponse,
)
def update_aspirasi(
    session: SessionDep, id: int, data_in: AspirasiUpdate
) -> AspirasiResponse:
    return crud.update_aspirasi(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_aspirasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.ASPIRASI, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_aspirasi(session: SessionDep, id: int) -> Message:
    return crud.delete_aspirasi(session=session, id=id)
