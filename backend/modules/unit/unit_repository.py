from typing import Any

from fastapi import HTTPException
from sqlmodel import Session, select, func

from modules.models import Message
from modules.unit.unit_model import (
    Unit,
    UnitCreate,
    UnitResponse,
    UnitResponses,
    UnitUpdate,
)


def create(
    *, session: Session, 
    data_in: UnitCreate
) -> Unit:
    data = Unit.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> UnitResponses:
    count_statement = select(func.count()).select_from(Unit)
    count = session.exec(count_statement).one()
    statement = select(Unit)
    st_select_all = session.exec(statement).all()

    repos = [UnitResponse.model_validate(repo) for repo in st_select_all]
    return UnitResponses(data=repos, count=count)


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(Unit, id)
    if not data:
        raise HTTPException(status_code=404, detail="Unit not found")

    return data


def update(
    *, session: Session, 
    id: int, 
    data_in: UnitUpdate,
) -> Unit:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Unit not found")

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    data.sqlmodel_update(update_data)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def delete(*, session: Session, id: int) -> Message:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Unit not found")

    session.delete(data)
    session.commit()

    return Message(message="Unit deleted successfully")

