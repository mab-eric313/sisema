import uuid
from datetime import time
from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import selectinload
from sqlmodel import Session, func, select

from modules.models import Message
from modules.persidangan.persidangan_model import (
    Persidangan,
    PersidanganCreate,
    PersidanganDetail,
    PersidanganPimpinanOption,
    PersidanganPimpinanOptions,
    PersidanganResponse,
    PersidanganResponses,
    PersidanganUpdate,
)
from modules.user.user_model import User
from modules.utils.utils_service import rel


def _validate_pimpinan(*, session: Session, id_pimpinan: uuid.UUID) -> None:
    user = session.get(User, id_pimpinan)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=422, detail="Pimpinan sidang harus merupakan pengguna aktif"
        )


def _validate_schedule(*, waktu_mulai: time, waktu_berakhir: time) -> None:
    if waktu_berakhir <= waktu_mulai:
        raise HTTPException(
            status_code=422,
            detail="Waktu berakhir harus setelah waktu mulai pada hari yang sama",
        )


def create(
    *, session: Session, 
    data_in: PersidanganCreate
) -> Persidangan:
    _validate_pimpinan(session=session, id_pimpinan=data_in.id_pimpinan)
    _validate_schedule(
        waktu_mulai=data_in.waktu_mulai, waktu_berakhir=data_in.waktu_berakhir
    )
    data = Persidangan.model_validate(data_in)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def read_all(*, session: Session) -> PersidanganResponses:
    count_statement = select(func.count()).select_from(Persidangan)
    count = session.exec(count_statement).one()
    statement = select(Persidangan).options(selectinload(rel(Persidangan.users)))
    st_select_all = session.exec(statement).all()

    datas = [PersidanganResponse.model_validate(data) for data in st_select_all]
    return PersidanganResponses(data=datas, count=count)


def read_pimpinan_options(*, session: Session) -> PersidanganPimpinanOptions:
    statement = (
        select(User)
        .where(User.is_active)
        .order_by(User.full_name, User.email)
    )
    users = session.exec(statement).all()
    data = [
        PersidanganPimpinanOption(
            id=user.id, full_name=user.full_name, email=user.email
        )
        for user in users
    ]
    return PersidanganPimpinanOptions(data=data, count=len(data))


def read_one(*, session: Session, id: int) -> Any:
    data = session.get(Persidangan, id)
    if not data:
        raise HTTPException(status_code=404, detail="Persidangan not found")

    return data


def update(
    *, session: Session, 
    id: int, 
    data_in: PersidanganUpdate,
) -> Persidangan:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Persidangan not found")

    if "id_pimpinan" in data_in.model_fields_set:
        if data_in.id_pimpinan is None:
            raise HTTPException(
                status_code=422,
                detail="Pimpinan sidang harus merupakan pengguna aktif",
            )
        _validate_pimpinan(session=session, id_pimpinan=data_in.id_pimpinan)

    update_data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    for nullable_field in ("agenda", "hasil"):
        if nullable_field in data_in.model_fields_set:
            update_data[nullable_field] = getattr(data_in, nullable_field)
    _validate_schedule(
        waktu_mulai=update_data.get("waktu_mulai", data.waktu_mulai),
        waktu_berakhir=update_data.get("waktu_berakhir", data.waktu_berakhir),
    )
    data.sqlmodel_update(update_data)

    session.add(data)
    session.commit()
    session.refresh(data)

    return data


def delete(*, session: Session, id: int) -> Message:
    data = read_one(session=session, id=id)
    if not data:
        raise HTTPException(status_code=404, detail="Persidangan not found")

    session.delete(data)
    session.commit()

    return Message(message="Persidangan deleted successfully")


def _select_with_relations(
    *,
    session: Session, 
    persidangan_obj: type[Persidangan],
    persidangan: Persidangan,
) -> Persidangan:
    statement = select(Persidangan).where(persidangan_obj.id == persidangan.id) \
        .options(
            selectinload(rel(Persidangan.users)),
        )

    return session.exec(statement).one()


def create_with_relations(
    *,
    session: Session,
    data_in: PersidanganCreate
) -> PersidanganDetail:
    persidangan = create(session=session, data_in=data_in)

    return PersidanganDetail.model_validate(
        _select_with_relations(
            session=session, persidangan_obj=Persidangan, persidangan=persidangan
        )
    )


def read_one_with_relations(*, session: Session, id: int) -> PersidanganDetail:
    persidangan = read_one(session=session, id=id)
    return PersidanganDetail.model_validate(
        _select_with_relations(
            session=session, persidangan_obj=Persidangan, persidangan=persidangan
        )
    )


def update_with_relations(
    *,
    session: Session,
    id: int, 
    data_in: PersidanganUpdate,
) -> PersidanganDetail:
    persidangan = update(session=session, id=id, data_in=data_in)

    return PersidanganDetail.model_validate(
        _select_with_relations(
            session=session, persidangan_obj=Persidangan, persidangan=persidangan
        )
    )

