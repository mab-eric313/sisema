from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import Session, col, select

from modules.anggaran_detail.anggaran_detail_model import (
    AnggaranDetail,
    AnggaranDetailCreate,
    AnggaranDetailResponse,
    AnggaranDetailResponses,
    AnggaranDetailUpdate,
)
from modules.anggaran.anggaran_model import Anggaran
from modules.models import Message


def _get_anggaran_or_404(session: Session, id: int) -> Anggaran:
    anggaran = session.get(Anggaran, id)
    if not anggaran:
        raise HTTPException(status_code=404, detail="Anggaran tidak ditemukan")
    return anggaran


def _get_detail_or_404(session: Session, id: int) -> AnggaranDetail:
    detail = session.get(AnggaranDetail, id)
    if not detail:
        raise HTTPException(status_code=404, detail="Detail anggaran tidak ditemukan")
    return detail


def create_anggaran_detail(
    *, session: Session, anggaran_id: int, data_in: AnggaranDetailCreate
) -> AnggaranDetail:
    anggaran = _get_anggaran_or_404(session, anggaran_id)
    data = AnggaranDetail.model_validate(data_in)
    anggaran.anggaran_details.append(data)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data


def read_anggaran_details(
    *, session: Session, anggaran_id: int, skip: int = 0, limit: int = 200
) -> AnggaranDetailResponses:
    count_statement = (
        select(func.count())
        .select_from(AnggaranDetail)
        .where(AnggaranDetail.id_anggaran == anggaran_id)
    )
    statement = (
        select(AnggaranDetail)
        .where(AnggaranDetail.id_anggaran == anggaran_id)
        .order_by(col(AnggaranDetail.id).asc())
    )
    count = session.exec(count_statement).one()
    rows = session.exec(statement.offset(skip).limit(limit)).all()
    details = [
        AnggaranDetailResponse.model_validate(detail, from_attributes=True)
        for detail in rows
    ]
    return AnggaranDetailResponses(data=details, count=count or 0)


def read_anggaran_detail(
    *, session: Session, anggaran_id: int, id: int
) -> AnggaranDetailResponse:
    detail = _get_detail_or_404(session, id)
    if detail.id_anggaran != anggaran_id:
        raise HTTPException(
            status_code=404,
            detail="Detail anggaran tidak ditemukan untuk anggaran ini",
        )
    return AnggaranDetailResponse.model_validate(detail, from_attributes=True)


def update_anggaran_detail(
    *,
    session: Session,
    anggaran_id: int,
    id: int,
    data_in: AnggaranDetailUpdate,
) -> AnggaranDetail:
    detail = _get_detail_or_404(session, id)
    if detail.id_anggaran != anggaran_id:
        raise HTTPException(
            status_code=404,
            detail="Detail anggaran tidak ditemukan untuk anggaran ini",
        )
    data = data_in.model_dump(exclude_unset=True, exclude_none=True)
    for key, value in data.items():
        setattr(detail, key, value)
    session.add(detail)
    session.commit()
    session.refresh(detail)
    return detail


def delete_anggaran_detail(*, session: Session, anggaran_id: int, id: int) -> Message:
    detail = _get_detail_or_404(session, id)
    if detail.id_anggaran != anggaran_id:
        raise HTTPException(
            status_code=404,
            detail="Detail anggaran tidak ditemukan untuk anggaran ini",
        )
    session.delete(detail)
    session.commit()
    return Message(message="Detail anggaran berhasil dihapus")
