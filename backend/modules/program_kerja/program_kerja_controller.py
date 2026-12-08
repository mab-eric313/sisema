from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.program_kerja import program_kerja_repository as crud
from modules.program_kerja.program_kerja_model import (
    ProgramKerjaResponse, 
    ProgramKerjaCreate, 
    ProgramKerja, 
    ProgramKerjaUpdate, 
    ProgramKerjaResponses
)


router = APIRouter(prefix="/program-kerja", tags=["Program Kerja"])

@router.post(
    "/",
    operation_id="create_program_kerja",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.PROKER, crud_action=pe.CREATE))
    ],
    response_model=ProgramKerjaResponse,
)
def create_program_kerja(session: SessionDep, data_in: ProgramKerjaCreate) -> ProgramKerja:
    return crud.create(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_program_kerjas",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PROKER, crud_action=pe.READ
    ))],
    response_model=ProgramKerjaResponses
)
def read_program_kerjas(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_program_kerja",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PROKER, crud_action=pe.READ
    ))],
    response_model=ProgramKerjaResponse
)
def read_program_kerja(session: SessionDep, id: int) -> ProgramKerjaResponse:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_program_kerja",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PROKER, crud_action=pe.UPDATE
    ))],
    response_model=ProgramKerjaResponse,
)
def update_program_kerja(
    session: SessionDep, id: int, data_in: ProgramKerjaUpdate
) -> ProgramKerja:
    return crud.update(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_program_kerja",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PROKER, crud_action=pe.DELETE,
    ))],
)
def delete_program_kerja(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)

