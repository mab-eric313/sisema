from modules.utils.utils_service import rel
from sqlalchemy.orm import selectinload
from typing import Any

from fastapi import HTTPException
from sqlmodel import Session, select, func

from modules.models import Message
from modules.pengawasan.pengawasan_model import (
    Pengawasan, 
    PengawasanCreate, 
    PengawasanDetail, 
    PengawasanResponses, 
    PengawasanResponse,
    PengawasanUpdate,
)


def create(
    *, session: Session, 
    data_in: PengawasanCreate
) -> Pengawasan:
    data = Pengawasan.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> PengawasanResponses:
    count_statement = select(func.count()).select_from(Pengawasan)
    count = session.exec(count_statement).one()
    statement = select(Pengawasan)
    st_select_all = session.exec(statement).all()

    datas = [PengawasanResponse.model_validate(data) for data in st_select_all]
    return PengawasanResponses(data=datas, count=count)


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(Pengawasan, id)
    if not data:
        raise HTTPException(status_code=404, detail="Pengawasan not found")

    return data


def update(
    *, session: Session, 
    id: int, 
    data_in: PengawasanUpdate,
) -> Pengawasan:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Pengawasan not found")

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    data.sqlmodel_update(update_data)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def delete(*, session: Session, id: int) -> Message:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Pengawasan not found")

    session.delete(data)
    session.commit()

    return Message(message="Pengawasan deleted successfully")


def _select_with_relations(
    *,
    session: Session, 
    pengawasan_obj: type[Pengawasan],
    pengawasan: Pengawasan,
) -> Pengawasan:
    statement = select(Pengawasan).where(pengawasan_obj.id == pengawasan.id) \
        .options(
            selectinload(rel(Pengawasan.program_kerjas)),
            selectinload(rel(Pengawasan.users)),
        )

    return session.exec(statement).one()


def create_with_relations(
    *,
    session: Session,
    data_in: PengawasanCreate
) -> PengawasanDetail:
    pengawasan = create(session=session, data_in=data_in)

    return PengawasanDetail.model_validate(
        _select_with_relations(
            session=session, pengawasan_obj=Pengawasan, pengawasan=pengawasan
        )
    )


def read_one_with_relations(*, session: Session, id: int) -> PengawasanDetail:
    pengawasan = read_one(session=session, id=id)
    return PengawasanDetail.model_validate(
        _select_with_relations(
            session=session, pengawasan_obj=Pengawasan, pengawasan=pengawasan
        )
    )


def update_with_relations(
    *,
    session: Session,
    id: int, 
    data_in: PengawasanUpdate,
) -> PengawasanDetail:
    pengawasan = update(session=session, id=id, data_in=data_in)

    return PengawasanDetail.model_validate(
        _select_with_relations(
            session=session, pengawasan_obj=Pengawasan, pengawasan=pengawasan
        )
    )
