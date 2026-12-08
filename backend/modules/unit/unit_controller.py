from typing import Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)
from modules.unit import unit_repository as crud
from modules.unit.unit_model import (
    UnitResponse, 
    UnitCreate, 
    Unit, 
    UnitUpdate, 
    UnitResponses
)


router = APIRouter(prefix="/unit", tags=["Unit"])

@router.post(
    "/",
    operation_id="create_unit",
    dependencies=[
        Depends(RequireManajemenAccess(nama_manajemen=mre.AKUN, crud_action=pe.CREATE))
    ],
    response_model=UnitResponse,
)
def create_unit(session: SessionDep, data_in: UnitCreate) -> Unit:
    return crud.create(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_units",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=UnitResponses
)
def read_units(session: SessionDep) -> Any:
    return crud.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_unit",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.READ
    ))],
    response_model=UnitResponse
)
def read_unit(session: SessionDep, id: int) -> UnitResponse:
    return crud.read_one(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_unit",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.UPDATE
    ))],
    response_model=UnitResponse,
)
def update_unit(
    session: SessionDep, id: int, data_in: UnitUpdate
) -> Unit:
    return crud.update(session=session, id=id, data_in=data_in)


@router.delete(
    "/{id}",
    operation_id="delete_unit",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.AKUN, crud_action=pe.DELETE,
    ))],
)
def delete_unit(session: SessionDep, id: int):
    return crud.delete(session=session, id=id)


