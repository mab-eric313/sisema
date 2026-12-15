from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import ManajemenRBACEnum as mre
from modules.manajemen_rbac.manajemen_rbac_model import PermissionEnum as pe
from modules.models import Message
from modules.periode_kepengurusan import periode_kepengurusan_repository
from modules.program_kerja import program_kerja_repository as crud
from modules.program_kerja.program_kerja_model import (
    ProgramKerja,
    ProgramKerjaCreate,
    ProgramKerjaOptions,
    ProgramKerjaResponse,
    ProgramKerjaResponses,
    ProgramKerjaUnitOption,
    ProgramKerjaUpdate,
)
from modules.unit import unit_repository

router = APIRouter(prefix="/program-kerja", tags=["Program Kerja"])


@router.post(
    "/",
    operation_id="create_program_kerja",
    dependencies=[
        Depends(
            RequireManajemenAccess(nama_manajemen=mre.PROKER, crud_action=pe.CREATE)
        )
    ],
    response_model=ProgramKerjaResponse,
)
def create_program_kerja(
    session: SessionDep, data_in: ProgramKerjaCreate
) -> ProgramKerja:
    return crud.create(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_program_kerjas",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.PROKER, crud_action=pe.READ))
    ],
    response_model=ProgramKerjaResponses,
)
def read_program_kerjas(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/options",
    operation_id="read_program_kerja_options",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.PROKER, crud_action=pe.READ))
    ],
    response_model=ProgramKerjaOptions,
)
def read_program_kerja_options(session: SessionDep) -> ProgramKerjaOptions:
    return ProgramKerjaOptions(
        units=[
            ProgramKerjaUnitOption(id=unit.id, nama=unit.nama)
            for unit in unit_repository.read_all(session=session).data
        ],
        periode_kepengurusan=periode_kepengurusan_repository.read_all(
            session=session
        ).data,
    )


@router.get(
    "/{id}",
    operation_id="read_program_kerja",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.PROKER, crud_action=pe.READ))
    ],
    response_model=ProgramKerjaResponse,
)
def read_program_kerja(session: SessionDep, id: int) -> ProgramKerjaResponse:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_program_kerja",
    dependencies=[
        Depends(
            RequireManajemenAccess(nama_manajemen=mre.PROKER, crud_action=pe.UPDATE)
        )
    ],
    response_model=ProgramKerjaResponse,
)
def update_program_kerja(
    session: SessionDep, id: int, data_in: ProgramKerjaUpdate
) -> ProgramKerja:
    return crud.update(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_program_kerja",
    dependencies=[
        Depends(
            RequireManajemenAccess(
                nama_manajemen=mre.PROKER,
                crud_action=pe.DELETE,
            )
        )
    ],
    response_model=Message,
)
def delete_program_kerja(session: SessionDep, id: int) -> Message:
    return crud.delete(session=session, id=id)
