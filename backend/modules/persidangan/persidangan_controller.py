from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import ManajemenRBACEnum as mre
from modules.manajemen_rbac.manajemen_rbac_model import PermissionEnum as pe
from modules.models import Message
from modules.persidangan import persidangan_repository as crud
from modules.persidangan.persidangan_model import (
    PersidanganCreate,
    PersidanganDetail,
    PersidanganPimpinanOptions,
    PersidanganResponses,
    PersidanganUpdate,
)

router = APIRouter(prefix="/persidangan", tags=["Persidangan"])

@router.post(
    "/",
    operation_id="create_persidangan",
    dependencies=[
        Depends(RequireManajemenAccess(
            nama_manajemen=mre.PERSIDANGAN, crud_action=pe.CREATE)
        )
    ],
    response_model=PersidanganDetail,
)
def create_persidangan(session: SessionDep, data_in: PersidanganCreate) -> PersidanganDetail:
    return crud.create_with_relations(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_persidangans",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PERSIDANGAN, crud_action=pe.READ
    ))],
    response_model=PersidanganResponses
)
def read_persidangans(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/options",
    operation_id="read_persidangan_pimpinan_options",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PERSIDANGAN, crud_action=pe.READ
    ))],
    response_model=PersidanganPimpinanOptions,
)
def read_persidangan_pimpinan_options(
    session: SessionDep,
) -> PersidanganPimpinanOptions:
    return crud.read_pimpinan_options(session=session)


@router.get(
    "/{id}",
    operation_id="read_persidangan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PERSIDANGAN, crud_action=pe.READ
    ))],
    response_model=PersidanganDetail
)
def read_persidangan(session: SessionDep, id: int) -> PersidanganDetail:
    return crud.read_one_with_relations(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_persidangan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PERSIDANGAN, crud_action=pe.UPDATE
    ))],
    response_model=PersidanganDetail,
)
def update_persidangan(
    session: SessionDep, id: int, data_in: PersidanganUpdate
) -> PersidanganDetail:
    return crud.update_with_relations(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_persidangan",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.PERSIDANGAN, crud_action=pe.DELETE,
    ))],
    response_model=Message,
)
def delete_persidangan(session: SessionDep, id: int) -> Message:
    return crud.delete(session=session, id=id)



