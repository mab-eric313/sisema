from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import Session, select

from modules.aspirasi.aspirasi_model import Aspirasi
from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import (
    AspirasiTindakLanjut,
    AspirasiTindakLanjutCreate,
    AspirasiTindakLanjutResponse,
    AspirasiTindakLanjutResponses,
    AspirasiTindakLanjutUpdate,
)
from modules.models import Message


def _get_parent_or_404(session: Session, aspirasi_id: int) -> Aspirasi:
    aspirasi = session.get(Aspirasi, aspirasi_id)
    if not aspirasi:
        raise HTTPException(status_code=404, detail="Aspirasi tidak ditemukan")
    return aspirasi


def _get_or_404(session: Session, id: int) -> AspirasiTindakLanjut:
    tindak_lanjut = session.get(AspirasiTindakLanjut, id)
    if not tindak_lanjut:
        raise HTTPException(status_code=404, detail="Tindak lanjut tidak ditemukan")
    return tindak_lanjut


def _ensure_parent(tindak_lanjut: AspirasiTindakLanjut, aspirasi_id: int) -> None:
    if tindak_lanjut.id_aspirasi != aspirasi_id:
        raise HTTPException(
            status_code=404,
            detail="Tindak lanjut tidak ditemukan untuk aspirasi ini",
        )


def create_tindak_lanjut(
    *, session: Session, aspirasi_id: int, data_in: AspirasiTindakLanjutCreate
) -> AspirasiTindakLanjut:
    aspirasi = _get_parent_or_404(session, aspirasi_id)
    tindak_lanjut = AspirasiTindakLanjut.model_validate(
        data_in, update={"id_aspirasi": aspirasi.id}
    )
    session.add(tindak_lanjut)
    session.commit()
    session.refresh(tindak_lanjut)
    return tindak_lanjut


def read_tindak_lanjuts(
    *, session: Session, aspirasi_id: int, skip: int = 0, limit: int = 200
) -> AspirasiTindakLanjutResponses:
    _get_parent_or_404(session, aspirasi_id)
    statement = select(AspirasiTindakLanjut).where(
        AspirasiTindakLanjut.id_aspirasi == aspirasi_id
    )
    count_statement = (
        select(func.count())
        .select_from(AspirasiTindakLanjut)
        .where(AspirasiTindakLanjut.id_aspirasi == aspirasi_id)
    )
    rows = session.exec(
        statement.order_by(AspirasiTindakLanjut.tanggal.desc())
        .offset(skip)
        .limit(limit)
    ).all()
    count = session.exec(count_statement).one()
    return AspirasiTindakLanjutResponses(data=rows, count=count or 0)


def read_tindak_lanjut(
    *, session: Session, aspirasi_id: int, id: int
) -> AspirasiTindakLanjutResponse:
    _get_parent_or_404(session, aspirasi_id)
    tindak_lanjut = _get_or_404(session, id)
    _ensure_parent(tindak_lanjut, aspirasi_id)
    return AspirasiTindakLanjutResponse.model_validate(
        tindak_lanjut, from_attributes=True
    )


def update_tindak_lanjut(
    *,
    session: Session,
    aspirasi_id: int,
    id: int,
    data_in: AspirasiTindakLanjutUpdate,
) -> AspirasiTindakLanjut:
    _get_parent_or_404(session, aspirasi_id)
    tindak_lanjut = _get_or_404(session, id)
    _ensure_parent(tindak_lanjut, aspirasi_id)
    for key, value in data_in.model_dump(
        exclude_unset=True, exclude_none=True
    ).items():
        setattr(tindak_lanjut, key, value)
    session.add(tindak_lanjut)
    session.commit()
    session.refresh(tindak_lanjut)
    return tindak_lanjut


def delete_tindak_lanjut(
    *, session: Session, aspirasi_id: int, id: int
) -> Message:
    _get_parent_or_404(session, aspirasi_id)
    tindak_lanjut = _get_or_404(session, id)
    _ensure_parent(tindak_lanjut, aspirasi_id)
    session.delete(tindak_lanjut)
    session.commit()
    return Message(message="Tindak lanjut aspirasi berhasil dihapus")
