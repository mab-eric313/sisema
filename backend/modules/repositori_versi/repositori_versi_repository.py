from fastapi import HTTPException
from typing import Any
import uuid
from sqlmodel import Session, func, select

from modules.models import Message
from modules.repositori_versi.repositori_versi_model import (
    RepositoriVersi,
    RepositoriVersiCreate,
    RepositoriVersiResponse,
    RepositoriVersiResponses,
    RepositoriVersiUpdate,
)


def create(
    *, session: Session, 
    data_in: RepositoriVersiCreate
) -> RepositoriVersi:
    data = RepositoriVersi.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> RepositoriVersiResponses:
    count_statement = select(func.count()).select_from(RepositoriVersi)
    count = session.exec(count_statement).one()
    statement = select(RepositoriVersi)
    st_select_all = session.exec(statement).all()

    repos = [RepositoriVersiResponse.model_validate(repo) for repo in st_select_all]
    return RepositoriVersiResponses(data=repos, count=count)


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(RepositoriVersi, id)
    if not data:
        raise HTTPException(status_code=404, detail="RepositoriVersi not found")

    return data


def update(
    *, session: Session, 
    id: int, 
    data_in: RepositoriVersiUpdate,
) -> RepositoriVersi:
    repositori = read_one(session=session, id=id)
    if not repositori:
        raise HTTPException(status_code=404, detail="Rpositori not found")

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    repositori.sqlmodel_update(update_data)

    session.add(repositori)
    session.commit()
    session.refresh(repositori)

    return repositori


def delete(*, session: Session, id: int) -> Message:
    repositori = read_one(session=session, id=id)
    if not repositori:
        raise HTTPException(status_code=404, detail="Rpositori not found")

    session.delete(repositori)
    session.commit()

    return Message(message="RepositoriVersi deleted successfully")

