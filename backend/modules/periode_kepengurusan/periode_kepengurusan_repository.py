from typing import Any

from fastapi import HTTPException
from sqlmodel import Session, select, func

from modules.models import Message
from modules.periode_kepengurusan.periode_kepengurusan_model import (
    PeriodeKepengurusan,
    PeriodeKepengurusanCreate,
    PeriodeKepengurusanResponse,
    PeriodeKepengurusanResponses,
    PeriodeKepengurusanUpdate,
)


def create(
    *, session: Session, 
    data_in: PeriodeKepengurusanCreate
) -> PeriodeKepengurusan:
    data = PeriodeKepengurusan.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> PeriodeKepengurusanResponses:
    count_statement = select(func.count()).select_from(PeriodeKepengurusan)
    count = session.exec(count_statement).one()
    statement = select(PeriodeKepengurusan)
    st_select_all = session.exec(statement).all()

    repos = [
        PeriodeKepengurusanResponse.model_validate(repo) for repo in st_select_all
    ]
    return PeriodeKepengurusanResponses(data=repos, count=count)


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(PeriodeKepengurusan, id)
    if not data:
        raise HTTPException(status_code=404, detail="Periode Kepengurusan not found")

    return data


def update(
    *, session: Session, 
    id: int, 
    data_in: PeriodeKepengurusanUpdate,
) -> PeriodeKepengurusan:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Periode Kepengurusan not found")

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    data.sqlmodel_update(update_data)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def delete(*, session: Session, id: int) -> Message:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="PeriodeKepengurusan not found")

    session.delete(data)
    session.commit()

    return Message(message="Periode Kepengurusan deleted successfully")


