from modules.utils.utils_service import rel
from sqlalchemy.orm import selectinload, QueryableAttribute
from typing import Any, cast, Type

from fastapi import HTTPException
from sqlmodel import Session, select, func, col

from modules.models import Message
from modules.user import user_repository as user_crud
from modules.unit import unit_repository as unit_crud
from modules.jabatan import jabatan_repository as jabatan_crud
from modules.periode_kepengurusan import (
    periode_kepengurusan_repository as periode_kepengurusan_crud
)
from modules.keanggotaan.keanggotaan_model import (
    Keanggotaan,
    KeanggotaanCreate,
    KeanggotaanDetail,
    KeanggotaanResponse,
    KeanggotaanResponses,
    KeanggotaanUpdate,
)


def create(
    *, session: Session, 
    data_in: KeanggotaanCreate
) -> Keanggotaan:
    data = Keanggotaan.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> KeanggotaanResponses:
    count_statement = select(func.count()).select_from(Keanggotaan)
    count = session.exec(count_statement).one()
    statement = select(Keanggotaan)
    st_select_all = session.exec(statement).all()

    datas = [KeanggotaanResponse.model_validate(data) for data in st_select_all]
    return KeanggotaanResponses(data=datas, count=count)


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(Keanggotaan, id)
    if not data:
        raise HTTPException(status_code=404, detail="Keanggotaan not found")

    return data


def update(
    *, session: Session, 
    id: int, 
    data_in: KeanggotaanUpdate,
) -> Keanggotaan:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Keanggotaan not found")

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    data.sqlmodel_update(update_data)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def delete(*, session: Session, id: int) -> Message:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Keanggotaan not found")

    session.delete(data)
    session.commit()

    return Message(message="Keanggotaan deleted successfully")


def select_with_relations(
    *,
    session: Session, 
    keanggotaan_obj: type[Keanggotaan],
    keanggotaan: Keanggotaan,
) -> Keanggotaan:
    statement = select(Keanggotaan).where(keanggotaan_obj.id == keanggotaan.id) \
        .options(
            selectinload(rel(Keanggotaan.user)),
            selectinload(rel(Keanggotaan.unit)),
            selectinload(rel(Keanggotaan.jabatan)),
            selectinload(rel(Keanggotaan.periode_kepengurusan)),
        )

    return session.exec(statement).one()


def create_with_relations(
    *,
    session: Session,
    data_in: KeanggotaanCreate
) -> KeanggotaanDetail:
    keanggotaan = create(session=session, data_in=data_in)

    return KeanggotaanDetail.model_validate(
        select_with_relations(
            session=session, keanggotaan_obj=Keanggotaan, keanggotaan=keanggotaan
        )
    )


def read_one_with_relations(*, session: Session, id: int) -> KeanggotaanDetail:
    keanggotaan = read_one(session=session, id=id)
    return KeanggotaanDetail.model_validate(
        select_with_relations(
            session=session, keanggotaan_obj=Keanggotaan, keanggotaan=keanggotaan
        )
    )


def update_with_relations(
    *,
    session: Session,
    id: int, 
    data_in: KeanggotaanUpdate,
) -> KeanggotaanDetail:
    keanggotaan = update(session=session, id=id, data_in=data_in)

    return KeanggotaanDetail.model_validate(
        select_with_relations(
            session=session, keanggotaan_obj=Keanggotaan, keanggotaan=keanggotaan
        )
    )
