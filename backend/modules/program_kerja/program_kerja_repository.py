from typing import Any

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, func, select

from modules.models import Message
from modules.program_kerja.program_kerja_model import (
    ProgramKerja,
    ProgramKerjaCreate,
    ProgramKerjaResponse,
    ProgramKerjaResponses,
    ProgramKerjaUpdate,
)


def create(*, session: Session, data_in: ProgramKerjaCreate) -> ProgramKerja:
    data = ProgramKerja.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> ProgramKerjaResponses:
    count_statement = select(func.count()).select_from(ProgramKerja)
    count = session.exec(count_statement).one()
    statement = select(ProgramKerja)
    st_select_all = session.exec(statement).all()

    datas = [ProgramKerjaResponse.model_validate(data) for data in st_select_all]
    return ProgramKerjaResponses(data=datas, count=count)


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(ProgramKerja, id)
    if not data:
        raise HTTPException(status_code=404, detail="Program Kerja not found")

    return data


def update(
    *,
    session: Session,
    id: int,
    data_in: ProgramKerjaUpdate,
) -> ProgramKerja:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Program Kerja not found")

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    data.sqlmodel_update(update_data)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def delete(*, session: Session, id: int) -> Message:
    data = read_one(session=session, id=id)
    session.delete(data)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Program kerja masih memiliki data terkait",
        ) from exc

    return Message(message="Program Kerja deleted successfully")
