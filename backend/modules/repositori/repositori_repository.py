from fastapi import HTTPException, UploadFile, File, Form, Depends
from sqlmodel import Session, func, select
from typing import Any
import uuid

from api.deps import CurrentUser
from modules.models import Message, ResourceType
from modules.repositori.repositori_model import (
    RepositoriCreate, 
    Repositori, 
    RepositoriUpdate, 
    RepositoriResponses, 
    RepositoriForm, 
    RepositoriFormUpdate, 
    RepositoriFormResponse,
)
from modules.repositori_versi import repositori_versi_repository as repo_versi
from modules.repositori_versi import repositori_versi_service as service_repo_versi
from modules.repositori_versi.repositori_versi_model import (
    RepositoriVersi,
    RepositoriVersiCreate,
    RepositoriVersiUpdate,
)
from modules.user.user_model import User


def create(*, session: Session, data_in: RepositoriCreate) -> Repositori:
    data = Repositori.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> RepositoriResponses:
    count_statement = select(func.count()).select_from(Repositori)
    count = session.exec(count_statement).one()
    statement = select(Repositori)
    st_select_all = session.exec(statement).all()

    repos = [Repositori.model_validate(repo) for repo in st_select_all]
    return RepositoriResponses(data=repos, count=count)


def read_one(*, session: Session, id: uuid.UUID) -> Any:
    repo = session.get(Repositori, id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repositori not found")

    return repo


def update(
    *, 
    session: Session, 
    id: uuid.UUID, 
    data_in: RepositoriUpdate,
) -> Repositori:
    repositori = read_one(session=session, id=id)
    if not repositori:
        raise HTTPException(status_code=404, detail="Rpositori not found")

    update_data = data_in.model_dump(exclude_unset=True)
    repositori.sqlmodel_update(update_data)

    session.add(repositori)
    session.commit()
    session.refresh(repositori)

    return repositori


def delete(*, session: Session, id: uuid.UUID) -> Message:
    repositori = read_one(session=session, id=id)
    if not repositori:
        raise HTTPException(status_code=404, detail="Rpositori not found")

    session.delete(repositori)
    session.commit()

    return Message(message="Repositori deleted successfully")


def create_form(
    *, 
    session: Session, 
    data_in: RepositoriForm, 
    file: UploadFile, 
    current_user: User,
    folder: str = "dokumen"
) -> RepositoriForm:
    repositori = create(
        session=session, 
        data_in=RepositoriCreate(
            nama_dokumen=data_in.nama_dokumen,
            jenis_dokumen=data_in.jenis_dokumen
        )
    )

    upload = service_repo_versi.upload_file(file=file, folder=f"sisema/{folder}")
    created_repo_versi = repo_versi.create(
        session=session,
        data_in=RepositoriVersiCreate(
            id_repositori=repositori.id,
            id_public=upload["public_id"],
            nama_file=data_in.nama_file,
            link_file=upload["secure_url"],
            versi=data_in.versi,
            resource_type=upload["resource_type"],
            id_uploaded_by=current_user.id,
        )
    )
    return RepositoriFormResponse(
        nama_dokumen=repositori.nama_dokumen,
        jenis_dokumen=repositori.jenis_dokumen,
        nama_file=created_repo_versi.nama_file,
        versi=created_repo_versi.versi,
        link_file=created_repo_versi.link_file,
        id_uploaded_by=created_repo_versi.id_uploaded_by,
    )


def read_one_form(*, session: Session, id: uuid.UUID) -> RepositoriFormResponse:
    repo = read_one(session=session, id=id)
    # TODO: I think `id=repo.id` would be error
    stmt = select(RepositoriVersi).where(
        RepositoriVersi.id_repositori == repo.id
    )
    temp = session.exec(stmt).first()
    if temp:
        result = temp
    repo_v = repo_versi.read_one(session=session, id=result.id)

    return RepositoriFormResponse(
        nama_dokumen=repo.nama_dokumen,
        jenis_dokumen=repo.jenis_dokumen,
        nama_file=repo_v.nama_file,
        versi=repo_v.versi,
        link_file=repo_v.link_file,
        id_uploaded_by=repo_v.id_uploaded_by,
    )


def update_form(
    *, 
    session: Session, 
    id: uuid.UUID, 
    data_in: RepositoriFormUpdate,
    file: UploadFile | None = None, 
    current_user: User,
    folder: str = "dokumen"
) -> RepositoriFormResponse:
    stmt_repo = select(Repositori).where(Repositori.id == id)
    exec_repo = session.exec(stmt_repo).one()
    repo = update(
        session=session, 
        id=id, 
        data_in=RepositoriUpdate(
            nama_dokumen=data_in.nama_dokumen if data_in.nama_dokumen \
                else exec_repo.nama_dokumen,
            jenis_dokumen=data_in.jenis_dokumen if data_in.jenis_dokumen \
                else exec_repo.jenis_dokumen,
        )
    )
    stmt = select(RepositoriVersi).where(
        RepositoriVersi.id_repositori == repo.id
    )
    temp = session.exec(stmt).first()
    if temp:
        result = temp
    else:
        raise HTTPException(
            status_code=404,
            detail="Could not find RepositoriVersi"
        )

    if file:
        upload = service_repo_versi.upload_file(file=file, folder=f"sisema/{folder}")
        repo_v = repo_versi.update(
            session=session, 
            id=result.id, 
            data_in=RepositoriVersiUpdate(
                id_public=upload["public_id"],
                nama_file=data_in.nama_file,
                link_file=upload["secure_url"],
                versi=data_in.versi,
                resource_type=upload["resource_type"],
                id_uploaded_by=current_user.id
            )
        )
    else:
        repo_v = repo_versi.update(
            session=session, 
            id=result.id, 
            data_in=RepositoriVersiUpdate(
                nama_file=data_in.nama_file,
                versi=data_in.versi,
                id_uploaded_by=current_user.id
            )
        )

    return RepositoriFormResponse(
        nama_dokumen=repo.nama_dokumen,
        jenis_dokumen=repo.jenis_dokumen,
        nama_file=repo_v.nama_file,
        link_file=repo_v.link_file,
        versi=repo_v.versi,
        id_uploaded_by=repo_v.id_uploaded_by
    )
