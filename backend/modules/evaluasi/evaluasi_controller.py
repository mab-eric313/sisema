from typing import Annotated, Any

from fastapi import APIRouter, Depends

from api.deps import RequireManajemenAccess, SessionDep, CurrentUser
from modules.evaluasi import evaluasi_repository as crud
from modules.evaluasi.evaluasi_model import (
    Evaluasi,
    EvaluasiCreate,
    EvaluasiUpdate,
    EvaluasiResponse,
    EvaluasiResponses,
)
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe,
    ManajemenRBACEnum as mre,
)
from modules.models import Message


router = APIRouter(prefix="/evaluasi", tags=["Evaluasi"])


@router.post(
    "/",
    operation_id="create_evaluasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.EVALUASI, crud_action=pe.CREATE))],
    response_model=EvaluasiResponse,
)
def create_evaluasi(
    session: SessionDep,
    data_in: EvaluasiCreate,
) -> Evaluasi:
    return crud.create_evaluasi(session=session, data_in=data_in)


@router.get(
    "/",
    operation_id="read_evaluasies",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.EVALUASI, crud_action=pe.READ))],
    response_model=EvaluasiResponses,
)
def read_evaluasies(
    session: SessionDep,
    id_program_kerja: int | None = None,
    status_filter: str | None = None,
) -> Any:
    return crud.read_evaluasies(
        session=session,
        id_program_kerja=id_program_kerja,
        status_filter=status_filter,
    )


@router.get(
    "/{id}",
    operation_id="read_evaluasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.EVALUASI, crud_action=pe.READ))],
    response_model=EvaluasiResponse,
)
def read_evaluasi(session: SessionDep, id: int) -> EvaluasiResponse:
    return crud.read_evaluasi(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_evaluasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.EVALUASI, crud_action=pe.UPDATE))],
    response_model=EvaluasiResponse,
)
def update_evaluasi(
    session: SessionDep,
    id: int,
    data_in: EvaluasiUpdate,
    current_user: CurrentUser,
) -> Evaluasi:
    from modules.user_role.user_role_model import UserRole
    from sqlmodel import select

    statement = select(UserRole).where(UserRole.id_user == current_user.id)
    user_role = session.exec(statement).first()
    role_name = user_role.roles.nama if user_role else None

    return crud.update_evaluasi(
        session=session,
        id=id,
        data_in=data_in,
        updated_by_role=role_name,
        updated_by_user_id=str(current_user.id),
    )


@router.delete(
    "/{id}",
    operation_id="delete_evaluasi",
    dependencies=[Depends(RequireManajemenAccess(nama_manajemen=mre.EVALUASI, crud_action=pe.DELETE))],
    response_model=Message,
)
def delete_evaluasi(session: SessionDep, id: int) -> Message:
    return crud.delete_evaluasi(session=session, id=id)
