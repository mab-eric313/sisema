from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import Session, col, select

from modules.anggaran.anggaran_model import (
    Anggaran,
    AnggaranCreate,
    AnggaranResponse,
    AnggaranResponses,
    AnggaranUpdate,
    StatusAnggaran,
)
from modules.models import Message


def _get_anggaran_or_404(session: Session, id: int) -> Anggaran:
    anggaran = session.get(Anggaran, id)
    if not anggaran:
        raise HTTPException(status_code=404, detail="Anggaran tidak ditemukan")
    return anggaran


def create_anggaran(
    *, session: Session, data_in: AnggaranCreate
) -> Anggaran:
    data = Anggaran.model_validate(data_in)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data


def read_anggarans(
    *,
    session: Session,
    skip: int = 0,
    limit: int = 200,
    id_program_kerja: int | None = None,
) -> AnggaranResponses:
    count_statement = select(func.count()).select_from(Anggaran)
    statement = select(Anggaran).order_by(col(Anggaran.id).asc())

    if id_program_kerja is not None:
        count_statement = count_statement.where(Anggaran.id_program_kerja == id_program_kerja)
        statement = statement.where(Anggaran.id_program_kerja == id_program_kerja)

    count = session.exec(count_statement).one()
    rows = session.exec(statement.offset(skip).limit(limit)).all()

    anggarans = [Anggaran.model_validate(a) for a in rows]
    return AnggaranResponses(data=anggarans, count=count or 0)


def read_anggaran(
    *, session: Session, id: int
) -> AnggaranResponse:
    anggaran = _get_anggaran_or_404(session, id)
    return AnggaranResponse(**{c.name: getattr(anggaran, c.name) for c in Anggaran.__table__.columns})


def update_anggaran(
    *,
    session: Session,
    id: int,
    data_in: AnggaranUpdate,
    updated_by_role: str | None = None,
    updated_by_user_id: str | None = None,
) -> Anggaran:
    anggaran = _get_anggaran_or_404(session, id)
    data = data_in.model_dump(exclude_unset=True, exclude_none=True)

    # KASEMA boleh approve/reject hanya jika status masih "diajukan"
    if updated_by_role == "KASEMA":
        target_status = data.get("status")
        if target_status:
            current_status = anggaran.status
            if current_status != StatusAnggaran.DIAJUKAN:
                raise HTTPException(
                    status_code=400,
                    detail="Hanya anggaran dengan status 'diajukan' yang dapat disetujui/ditolak"
                )
            if target_status not in (StatusAnggaran.DISETUJUI, StatusAnggaran.DITOLAK):
                raise HTTPException(
                    status_code=400,
                    detail="KASEMA hanya dapat mengubah status menjadi 'disetujui' atau 'ditolak'"
                )
            anggaran.approved_at = anggaran.approved_at or None
            anggaran.approved_by = None

    data.pop("approved_by", None)
    data.pop("approved_at", None)

    for key, value in data.items():
        setattr(anggaran, key, value)

    session.add(anggaran)
    session.commit()
    session.refresh(anggaran)
    return anggaran


def delete_anggaran(*, session: Session, id: int) -> Message:
    anggaran = _get_anggaran_or_404(session, id)
    session.delete(anggaran)
    session.commit()
    return Message(message="Anggaran berhasil dihapus")


