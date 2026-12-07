import uuid
from typing import Annotated, Any
import cloudinary
from fastapi import UploadFile, File, APIRouter, HTTPException, Depends, Form

from api.deps import RequireManajemenAccess, SessionDep, CurrentUser
from modules.repositori import repositori_repository as crud_repo
from modules.repositori_versi.repositori_versi_model import RepositoriVersiCreate
from modules.repositori.repositori_model import (
    Repositori, 
    RepositoriCreate,
    RepositoriForm, 
    RepositoriFormUpdate, 
    RepositoriFormResponse,
    RepositoriResponses
)
from modules.repositori_versi import repositori_versi_repository as crud_repo_versi
from modules.repositori_versi import repositori_versi_service as service_repo_versi
from modules.manajemen_rbac.manajemen_rbac_model import (
    PermissionEnum as pe, ManajemenRBACEnum as mre
)


router = APIRouter(prefix="/repositori", tags=["Repositori"])

@router.post(
    "/",
    operation_id="create_repositori",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.REPOSITORI, crud_action=pe.CREATE
    ))],
    response_model=RepositoriFormResponse
)
def create_repositori(
    session: SessionDep,
    form_in: Annotated[RepositoriForm, Form()],
    file: Annotated[UploadFile, File(...)],
    current_user: CurrentUser,
    folder: str = "dokumen",
):
    repo = crud_repo.create_form(
        session=session, 
        data_in=form_in, 
        file=file, 
        current_user=current_user,
        folder=folder
    )

    return repo


@router.get(
    "/",
    operation_id="read_repositories",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.REPOSITORI, crud_action=pe.READ
    ))],
    response_model=RepositoriResponses
)
def read_repositories(session: SessionDep) -> Any:
    return crud_repo.read_all(session=session)


@router.get(
    "/{id}",
    operation_id="read_repositori",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.REPOSITORI, crud_action=pe.READ
    ))],
    response_model=RepositoriFormResponse
)
def read_repositori(session: SessionDep, id: uuid.UUID) -> RepositoriFormResponse:
    return crud_repo.read_one_form(session=session, id=id)


@router.patch(
    "/{id}",
    operation_id="update_repositori",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.REPOSITORI, crud_action=pe.UPDATE,
    ))],
    response_model=RepositoriFormResponse
)
def update_repositori(
    session: SessionDep, 
    id: uuid.UUID, 
    data_in: Annotated[RepositoriFormUpdate, Form()],
    current_user: CurrentUser,
    file: Annotated[UploadFile | None, File(...)] = None,
    folder: str = "dokumen",
) -> RepositoriFormResponse:
    return crud_repo.update_form(
        session=session, 
        id=id, 
        data_in=data_in,
        file=file,
        current_user=current_user,
        folder=folder
    )


@router.delete(
    "/{id}",
    operation_id="delete_repositori",
    dependencies=[Depends(RequireManajemenAccess(
        nama_manajemen=mre.REPOSITORI, crud_action=pe.DELETE,
    ))],
)
def delete_repositori(session: SessionDep, id: uuid.UUID):
    return crud_repo.delete(session=session, id=id)
