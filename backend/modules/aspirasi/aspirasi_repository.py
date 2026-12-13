from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import Session, select

from modules.aspirasi.aspirasi_model import (
    Aspirasi,
    AspirasiCreate,
    AspirasiResponse,
    AspirasiResponses,
    AspirasiUpdate,
)
from modules.models import Message


def _response(aspirasi: Aspirasi) -> AspirasiResponse:
    return AspirasiResponse.from_aspirasi(aspirasi)


def _get_or_404(session: Session, id: int) -> Aspirasi:
    aspirasi = session.get(Aspirasi, id)
    if not aspirasi:
        raise HTTPException(status_code=404, detail="Aspirasi tidak ditemukan")
    return aspirasi


def create_aspirasi(*, session: Session, data_in: AspirasiCreate) -> AspirasiResponse:
    aspirasi = Aspirasi.model_validate(data_in)
    session.add(aspirasi)
    session.commit()
    session.refresh(aspirasi)
    return _response(aspirasi)


def read_aspirasies(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 200,
    status: str | None = None,
    kategori: str | None = None,
) -> AspirasiResponses:
    statement = select(Aspirasi)
    count_statement = select(func.count()).select_from(Aspirasi)
    if status is not None:
        statement = statement.where(Aspirasi.status == status)
        count_statement = count_statement.where(Aspirasi.status == status)
    if kategori is not None:
        statement = statement.where(Aspirasi.kategori == kategori)
        count_statement = count_statement.where(Aspirasi.kategori == kategori)
    rows = session.exec(
        statement.order_by(Aspirasi.tanggal_masuk.desc()).offset(skip).limit(limit)
    ).all()
    count = session.exec(count_statement).one()
    return AspirasiResponses(
        data=[_response(row) for row in rows], count=count or 0
    )


def read_aspirasi(*, session: Session, id: int) -> AspirasiResponse:
    return _response(_get_or_404(session, id))


def update_aspirasi(
    *, session: Session, id: int, data_in: AspirasiUpdate
) -> AspirasiResponse:
    aspirasi = _get_or_404(session, id)
    for key, value in data_in.model_dump(
        exclude_unset=True, exclude_none=True
    ).items():
        setattr(aspirasi, key, value)
    session.add(aspirasi)
    session.commit()
    session.refresh(aspirasi)
    return _response(aspirasi)


def delete_aspirasi(*, session: Session, id: int) -> Message:
    aspirasi = _get_or_404(session, id)
    session.delete(aspirasi)
    session.commit()
    return Message(message="Aspirasi berhasil dihapus")
